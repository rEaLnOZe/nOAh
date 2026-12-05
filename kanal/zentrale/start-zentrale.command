#!/bin/bash
# Mac: Doppelklick startet die Zentrale mit Verbindung zu Claude Code
cd "$(dirname "$0")/../.." && (sleep 1; open http://localhost:4747) & node kanal/zentrale/bridge.mjs
