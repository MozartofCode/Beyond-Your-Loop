#!/bin/bash
# Copies this case's fixtures into the run's empty working directory.
set -e
cp -R "$(cd "$(dirname "$0")" && pwd)/resources" ./resources
