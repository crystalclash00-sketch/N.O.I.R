use std::sync::Mutex;
use std::net::{SocketAddr, TcpStream};
use std::time::Duration;
use tauri::{Manager, RunEvent};
use tauri_plugin_shell::{process::CommandChild, ShellExt};

struct BackendProcess(Mutex<Option<CommandChild>>);

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            #[cfg(desktop)]
            {
                // The Windows installer bundles this sidecar. If another N.O.I.R.
                // backend already owns the port, keep the UI alive and let the
                // frontend health monitor connect to that existing instance.
                // Reuse a backend that is already listening instead of spawning
                // a second Uvicorn process that immediately fails on port 8000.
                let address = SocketAddr::from(([127, 0, 0, 1], 8000));
                let existing_backend = TcpStream::connect_timeout(&address, Duration::from_millis(350)).is_ok();
                if existing_backend {
                    eprintln!("N.O.I.R. detected an existing local backend on 127.0.0.1:8000; reusing it.");
                } else {
                    match app.shell().sidecar("binaries/noir-backend") {
                        Ok(command) => match command.args(["--host", "127.0.0.1", "--port", "8000"]).spawn() {
                            Ok((mut events, child)) => {
                                // Preserve backend stdout/stderr in the desktop log.
                                // Discarding these events made startup failures opaque.
                                tauri::async_runtime::spawn(async move {
                                    while let Some(event) = events.recv().await {
                                        eprintln!("N.O.I.R. backend sidecar: {:?}", event);
                                    }
                                });
                                app.manage(BackendProcess(Mutex::new(Some(child))));
                            }
                            Err(error) => {
                                eprintln!("N.O.I.R. backend sidecar did not start: {error}");
                            }
                        },
                        Err(error) => {
                            eprintln!("N.O.I.R. backend sidecar is not bundled in this build: {error}");
                        }
                    }
                }
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building N.O.I.R. desktop application");

    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            if let Some(state) = handle.try_state::<BackendProcess>() {
                if let Ok(mut child) = state.0.lock() {
                    if let Some(mut process) = child.take() {
                        let _ = process.kill();
                    }
                }
            }
        }
    });
}
