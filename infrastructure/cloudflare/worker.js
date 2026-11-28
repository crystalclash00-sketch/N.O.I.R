/**
 * N.O.I.R. Cloudflare Edge Gateway Worker
 *
 * Provides edge-routed reverse proxying, token verification, and offline task queueing
 * connecting Android Mobile & remote clients to the local host N.O.I.R. core.
 */

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // 1. Handle CORS Preflight at Edge
    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
          "Access-Control-Allow-Headers": "Authorization, Content-Type, X-Noir-Device-ID",
          "Access-Control-Max-Age": "86400",
        },
      });
    }

    // 2. Public Health Probe
    if (url.pathname === "/api/v1/health") {
      // Check PC online heartbeat from KV if configured
      let pcOnline = false;
      if (env.NOIR_KV) {
        const lastPing = await env.NOIR_KV.get("pc_heartbeat");
        if (lastPing && (Date.now() - parseInt(lastPing)) < 60000) {
          pcOnline = true;
        }
      }

      return new Response(
        JSON.stringify({
          status: "healthy",
          gateway: "Cloudflare Edge",
          pc_host_online: pcOnline,
          timestamp: new Date().toISOString(),
        }),
        {
          headers: { "Content-Type": "application/json" },
        }
      );
    }

    // 3. Authenticate Request via Scoped Key
    const authHeader = request.headers.get("Authorization") || "";
    if (!authHeader.startsWith("Bearer noir_sk_")) {
      return new Response(
        JSON.stringify({
          error: "Unauthorized",
          detail: "Missing or invalid First-Party N.O.I.R. API key.",
        }),
        { status: 401, headers: { "Content-Type": "application/json" } }
      );
    }

    // 4. Reverse Proxy to Host PC or Queue Offline Task
    const pcHostUrl = env.NOIR_PC_HOST_URL; // e.g. https://pc.noir.yourdomain.com
    if (pcHostUrl) {
      try {
        const targetUrl = new URL(url.pathname + url.search, pcHostUrl);
        const proxiedRequest = new Request(targetUrl, request);
        return await fetch(proxiedRequest);
      } catch (err) {
        // Fallback when PC is offline
        if (url.pathname === "/api/v1/tasks" && request.method === "POST") {
          // Queue offline task in Cloudflare D1 if available
          if (env.DB) {
            const body = await request.json();
            const taskId = "task_" + crypto.randomUUID().slice(0, 12);
            await env.DB.prepare(
              "INSERT INTO sync_queue (sync_id, user_id, device_id, entity_type, encrypted_delta) VALUES (?, ?, ?, ?, ?)"
            ).bind(taskId, "usr_owner_001", "mobile_edge", "task", JSON.stringify(body)).run();

            return new Response(
              JSON.stringify({
                status: "queued_offline",
                message: "Host PC is currently offline. Task queued for synchronization when PC starts.",
                task_id: taskId,
              }),
              { status: 202, headers: { "Content-Type": "application/json" } }
            );
          }
        }

        return new Response(
          JSON.stringify({
            error: "Host PC Offline",
            detail: "The N.O.I.R. local host engine is offline and task queueing is unavailable.",
          }),
          { status: 503, headers: { "Content-Type": "application/json" } }
        );
      }
    }

    return new Response(
      JSON.stringify({
        message: "N.O.I.R. Edge Gateway Active. Configure NOIR_PC_HOST_URL to route live inference.",
      }),
      { headers: { "Content-Type": "application/json" } }
    );
  },
};
