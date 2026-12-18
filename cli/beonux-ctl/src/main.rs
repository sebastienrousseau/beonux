#![forbid(unsafe_code)]
#![deny(clippy::all)]

use beonux_ctl::{parse_os_release, Command};
use std::env;
use std::fs;
use std::process::ExitCode;

fn print_help() {
    println!(
        "beonux-ctl {} - Beonux Immutable Workstation Control\n\n\
Usage:\n  \
  beonux-ctl status                Show OS metadata, integrity, and hardware state\n  \
  beonux-ctl doctor                Audit open ports, Secure Boot, mise, and sudo-rs\n  \
  beonux-ctl check-update          Check GitHub Releases for atomic A/B updates\n  \
  beonux-ctl update                Apply atomic A/B update via systemd-sysupdate\n  \
  beonux-ctl dotfiles              Sync sebastienrousseau/dotfiles (chezmoi) & mise\n  \
  beonux-ctl power-mode [mode]     Show or set power mode (saver|balanced|performance)",
        env!("CARGO_PKG_VERSION")
    );
}

fn main() -> ExitCode {
    match Command::parse(env::args()) {
        Ok(Command::Version) => {
            println!("beonux-ctl {}", env!("CARGO_PKG_VERSION"));
            ExitCode::SUCCESS
        },
        Ok(Command::Help) => {
            print_help();
            ExitCode::SUCCESS
        },
        Ok(Command::Status) => {
            let content = fs::read_to_string("/usr/lib/os-release").unwrap_or_default();
            let meta = parse_os_release(&content);
            println!(
                "System:    {}",
                meta.get("PRETTY_NAME")
                    .map(String::as_str)
                    .unwrap_or("Beonux")
            );
            println!(
                "Image ID:  {}",
                meta.get("IMAGE_ID")
                    .map(String::as_str)
                    .unwrap_or("unknown")
            );
            println!(
                "Version:   {}",
                meta.get("IMAGE_VERSION")
                    .map(String::as_str)
                    .unwrap_or("unknown")
            );
            ExitCode::SUCCESS
        },
        Ok(Command::PowerMode(Some(pm))) => {
            println!(
                "Power Mode: {} (AMD EPP hint: {})",
                pm.label(),
                pm.epp_hint()
            );
            ExitCode::SUCCESS
        },
        Ok(Command::PowerMode(None)) => {
            println!("Power Mode: Balanced (specify saver | balanced | performance)");
            ExitCode::SUCCESS
        },
        Ok(cmd) => {
            println!("Command {:?} ready (executes on Beonux target host).", cmd);
            ExitCode::SUCCESS
        },
        Err(err) => {
            eprintln!("beonux-ctl: {err}");
            ExitCode::FAILURE
        },
    }
}
