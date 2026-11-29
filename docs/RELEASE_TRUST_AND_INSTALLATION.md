# N.O.I.R. Release Trust, Signing & Installation

## Current distribution status

The current CI workflow produces **test artifacts**, not trusted public releases.

- Windows: Tauri MSI/NSIS installers are built by GitHub Actions but are not Authenticode-signed. Windows SmartScreen can therefore show an unknown-publisher or reputation warning.
- Android: CI currently builds a debug APK. Android debug builds are signed with the Android debug key, not the project's production release key. Sideloading can trigger Play Protect or "install unknown apps" warnings.
- The repository's historical `v2.0.0` release contains manually attached ZIP links rather than normal GitHub Release assets. Those old downloads must not be treated as verified or signed installers.
- Passing CI proves that the configured build steps completed. It does not prove that an executable is malware-free, publisher-authenticated, or trusted by every device.

Do not tell users to disable antivirus, Play Protect, SmartScreen, or browser download protection. Do not describe an unsigned test build as a safe public release.

## What the CI packages mean

The workflow now labels outputs clearly:

- `noir-windows-unsigned-ci`: short-lived Windows test package with SHA-256 checksums and an unsigned-build notice.
- `noir-android-debug-ci`: short-lived debug APK package with SHA-256 checksum and a testing-only notice.

GitHub Actions artifacts are temporary CI outputs (14-day retention in this workflow), not permanent public release downloads.

## Requirements before a public Windows release

1. Obtain an Authenticode code-signing certificate issued by a certificate authority accepted by Windows.
2. Protect the private key. Store the certificate and password only as GitHub Actions encrypted secrets; never commit a PFX, private key, or password.
3. Sign every distributed EXE and MSI with SHA-256 and a trusted RFC 3161 timestamp.
4. Verify signatures in CI with `signtool verify /pa /all /v`; fail the release if any installer is unsigned or verification fails.
5. Publish the signed installer from a stable HTTPS domain/GitHub Release, with SHA-256 checksums, release notes, source tag, and build provenance.
6. Submit a suspected false positive to Microsoft Security Intelligence for review. Do not rename, pack, obfuscate, or otherwise modify the executable to evade detection.

A valid signature authenticates the publisher and detects tampering. It does not guarantee instant SmartScreen reputation or guarantee that every security product will produce no warning. Reputation may take time to build. Microsoft Store distribution is another route to a more familiar installation experience, subject to its review and account requirements.

## Requirements before a public Android release

1. Create a production Android signing key and keep it backed up securely.
2. Store keystore bytes and passwords only in encrypted CI secrets. Never commit the keystore or passwords.
3. Build a release APK/AAB and sign it with the production key. Verify it with Android build tools before publishing.
4. Keep the same signing identity for future updates; otherwise existing users may be unable to update in place.
5. Prefer Google Play distribution with Play App Signing where practical. For direct APK distribution, publish the signer identity, version, SHA-256 checksum and installation instructions.
6. Do not distribute the CI debug APK as the public production download.

A self-signed/privately signed APK distributed outside Google Play may still receive a Play Protect or unknown-source warning. No developer can legitimately guarantee that all Android devices will suppress every warning.

## Integrity checks

SHA-256 checksums let a user compare a downloaded file with the hash published by the same release. They detect accidental corruption or a changed download, but a checksum alone does not prove that the program is safe or identify its publisher. A signed release and a trustworthy distribution channel are still required.

## Release gate

A public release must not be published until all of the following are true:

- Windows installer signature is valid and timestamped.
- Android release package uses the production signing identity.
- CI tests and platform builds pass.
- SHA-256 files are generated and independently checked.
- Release assets are attached directly to the GitHub Release (not undocumented manual attachment URLs).
- Release notes identify version, supported OS, signing identity, checksums, and known limitations.
- A maintainer has inspected the final release packages and their security scan results.
