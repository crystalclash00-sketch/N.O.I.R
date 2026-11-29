use std::{
    fs::{create_dir_all, OpenOptions},
    io::{Read, Write},
    net::{SocketAddr, TcpStream},
    path::PathBuf,
    sync::{Arc, Mutex},
    time::Duration,
};
use tauri::{Manager, RunEvent};
use tauri_plugin_shell::{process::CommandChild, ShellExt};

struct BackendProcess(Mutex<Option<CommandChild>>);

fn backend_log_path() -> PathBuf {
    let base = std::env::var_os("LOCALAPPDATA")
        .map(PathBuf::from)
        .unwrap_or_else(std::env::temp_dir);
    base.join("N.O.I.R").join("logs").join("desktop-backend.log")
}

fn append_backend_log(log: &Arc<Mutex<std::fs::File>>, message: impl AsRef<str>) {
    if let Ok(mut file) = log.lock() {
        let _ = writeln!(
            file,
            "{} {}",
            chrono_like_timestamp(),
            message.as_ref()
        );
        let _ = file.flush();
    }
}

fn chrono_like_timestamp() -> String {
    // Keep diagnostics dependency-free; the OS log file remains useful without a clock crate.
    format!("{:?}", std::time::SystemTime::now())
}

fn backend_health_check(address: &SocketAddr) -> Result<bool, String> {
    let mut stream = match TcpStream::connect_timeout(address, Duration::from_millis(500)) {
        Ok(stream) => stream,
        Err(_) => return Ok(false),
    };
    stream
        .set_read_timeout(Some(Duration::from_secs(2)))
        .map_err(|error| format!("could not set health-check timeout: {error}"))?;
    stream
        .set_write_timeout(Some(Duration::from_secs(2)))
        .map_err(|error| format!("could not set health-check timeout: {error}"))?;
    stream
        .write_all(b"GET /api/v1/health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n")
        .map_err(|error| format!("could not query existing listener: {error}"))?;
    let mut response = [0_u8; 256];
    let count = stream
        .read(&mut response)
        .map_err(|error| format!("existing listener did not answer health check: {error}"))?;
    let response = String::from_utf8_lossy(&response[..count]);
    Ok(response.starts_with("HTTP/1.1 200") || response.starts_with("HTTP/1.0 200"))
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            #[cfg(desktop)]
            {
                let log_path = backend_log_path();
                if let Some(parent) = log_path.parent() {
                    let _ = create_dir_all(parent);
                }
                let log_file = OpenOptions::new()
                    .create(true)
                    .append(true)
                    .open(&log_path)
                    .map_err(|error| format!("cannot open backend log {}: {error}", log_path.display()))?;
                let log = Arc::new(Mutex::new(log_file));
                append_backend_log(&log, "Desktop host starting backend initialization.");

                let address = SocketAddr::from(([127, 0, 0, 1], 8000));
                match backend_health_check(&address) {
                    Ok(true) => {
                        append_backend_log(&log, "A healthy N.O.I.R. backend already owns 127.0.0.1:8000; reusing it.");
                    }
                    Ok(false) => {
                        match app.shell().sidecar("binaries/noir-backend") {
                            Ok(command) => match command.args(["--host", "127.0.0.1", "--port", "8000"]).spawn() {
                                Ok((mut events, child)) => {
                                    append_backend_log(&log, format!("Backend sidecar spawned (pid {}).", child.pid()));
                                    let event_log = Arc::clone(&log);
                                    tauri::async_runtime::spawn(async move {
                                        while let Some(event) = events.recv().await {
                                            append_backend_log(&event_log, format!("Sidecar event: {event:?}"));
                                        }
                                        append_backend_log(&event_log, "Sidecar event stream closed.");
                                    });
                                    app.manage(BackendProcess(Mutex::new(Some(child))));
                                }
                                Err(error) => {
                                    append_backend_log(&log, format!("ERROR: backend sidecar failed to spawn: {error}"));
                                }
                            },
                            Err(error) => {
                                append_backend_log(&log, format!("ERROR: bundled backend sidecar could not be resolved: {error}"));
                            }
                        }
                    }
                    Err(error) => {
                        append_backend_log(&log, format!("ERROR: port 8000 is occupied by a non-N.O.I.R. or unhealthy listener: {error}"));
                    }
                }
                append_backend_log(&log, format!("Backend startup log: {}", log_path.display()));
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building N.O.I.R. desktop application");

    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            if let Some(state) = handle.try_state::<BackendProcess>() {
                if let Ok(mut child) = state.0.lock() {
                    if let Some(process) = child.take() {
                        let _ = process.kill();
                    }
                }
            }
        }
    });
}
