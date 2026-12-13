# Remote browser access

From the repository root run:

    python3 -m remote.server

Copy the printed access token into the browser at http://127.0.0.1:8765.

For access from another computer, enable SSH on the Fedora host (review firewall and SSH authentication settings first):

    sudo dnf install openssh-server
    sudo systemctl enable --now sshd

On the client, create a tunnel (replace USER and HOST with your Fedora login and reachable IP):

    ssh -N -L 8765:127.0.0.1:8765 USER@HOST

Keep the tunnel running and open http://127.0.0.1:8765 on the client. Android requires an SSH client supporting local port forwarding. For access outside the home network, use a private VPN or mesh VPN to reach SSH; do not forward the web server or Ollama ports on your router.

The server is loopback-only and requires a random session token. It uses plain HTTP inside the encrypted SSH tunnel. No browser token persistence, chat history, streaming or concurrent requests. All users share the server's search archive. Do not use as a public or multi-tenant service. The token is printed to the terminal; keep it private. Stop with Ctrl+C. Live deployment has not been verified.
