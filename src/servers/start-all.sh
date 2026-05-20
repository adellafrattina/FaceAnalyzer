#!/bin/bash

gnome-terminal -- bash -c "cd auth && ./start.sh; exec bash"
gnome-terminal -- bash -c "cd main && ./start.sh; exec bash"
gnome-terminal -- bash -c "cd worker && ./start.sh; exec bash"
