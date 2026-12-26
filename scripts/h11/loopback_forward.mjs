// HER-11 (ADR-0029, 025-E): TCP forwarder for the H11 local search.
//
// The web container that holds the H11 snapshot runs on an internal Docker network, with no
// route to the outside. This forwarder is the only container with a published port, bound to
// 127.0.0.1 on the host; it relays bytes to the web container and nothing else. Standard
// library only; it logs nothing and never reads the content it relays.
import net from "node:net";

// 028: the target is the web service of the campaign stack when H11_FORWARD_TARGET is set.
const TARGET = process.env.H11_FORWARD_TARGET || "h11-web";
const PORT = 3000;

net.createServer((client) => {
  const upstream = net.connect(PORT, TARGET);
  const close = () => { client.destroy(); upstream.destroy(); };
  for (const socket of [client, upstream]) {
    socket.on("error", close);
    socket.on("close", close);
  }
  client.pipe(upstream);
  upstream.pipe(client);
}).listen(PORT, "0.0.0.0");
