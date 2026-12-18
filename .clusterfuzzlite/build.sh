#!/bin/bash -eu
cd "$SRC/beonux"
cargo fuzz build --release
for fuzzer in $(cargo fuzz list); do
    cp "fuzz/target/x86_64-unknown-linux-gnu/release/$fuzzer" "$OUT/"
done
