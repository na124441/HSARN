# Bayesian Risk Calculator (Electron demo)

A tiny Electron (or plain-web) application that visualises a Bayesian Network used in the **HSARN** system and computes a single *risk* value from user-provided evidence.

## Features

* Interactive D3 diagram of the network topology.
* Sliders for the three parent variables (`B_intact`, `B_flood`, `B_seismic`).
* Real-time Bayesian inference with **bayesjs** (exact inference on discrete CPTs).
* Simple weighted blending of `R_collapse` and `R_entrance` into a final risk score.
* Auto-generated textual explanation (what the UI shows to a commander).
* Works both as an **Electron desktop app** and as a **stand-alone web page** (`index.html`).

## Prerequisites

* Node.js >= 18
* npm (comes with Node)

## Installation

```bash
git clone <repo-url> bayes-risk-app
cd bayes-risk-app
npm install
```

## Run as Electron desktop app

```bash
npm start
```

A window will open showing the diagram, sliders, and a **Compute risk** button.

## Run as plain web app (no Electron)

```bash
# You can just open index.html in a browser, but for a nicer dev server:
npx parcel index.html --open
```

The UI works identically - the only difference is that the heavy BN calculation runs directly in the page (no IPC).

## Customising the network

* Edit `bn/network.json` to add/remove nodes / edges (the diagram updates automatically).  
* Edit `bn/cpt.json` to change the conditional probability tables.  
* Adjust blending weights in `renderer.js` (`wCollapse`, `wEntrance`).  

## License

MIT - feel free to reuse / extend for your own disaster-response project.
