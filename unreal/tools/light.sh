#!/bin/bash
# light.sh [mats]    rebuilds /Game/Maps/LIGHT (sun, sky, haze, eye), with "mats" also the master materials in /Game/Core. Only LIGHT runs it
cd "$HOME/demos/backyard-pov/unreal/tools"; f=../Backyard/Content/Maps/LIGHT.umap; cp $f ../Backyard/Saved/LIGHT.bak.umap; ./ue.sh ue_light.py x $1; ls -la --time-style=+%T $f; date +%T
