"""Write the static pages of rattle-stack.github.io from the text in this file.

Standard library only. Run `python3 build.py` to rewrite the pages in place,
or `python3 build.py --check` to fail when a committed page is out of date.
"""
import argparse
from html import escape
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
BASE = "https://rattle-stack.github.io/"
REGISTRY = BASE + "registry/"
TOOLS = "https://github.com/rattle-stack/tools"
CORE = "https://github.com/rattle-stack/core"
CLIENT = "0.23.0"
CORE_VERSION = "0.26.0"
# The Core version whose examples the current client carries. Other versions give a blank project.
STARTER_CORE = "0.26.0"
INSTALL = f'python3 -m pip install "rattle-init=={CLIENT}"'
# Public by design. Search engines that support IndexNow read it back from /KEY.txt.
INDEXNOW_KEY = "d434c5c163305bad9586d07c85b94874"


def code(text: str) -> str:
    return f"<pre><code>{escape(text.strip(chr(10)))}</code></pre>"


def page(path: str, title: str, summary: str, body: str, current: str = "") -> str:
    depth = path.count("/")
    root = "../" * depth or "./"
    marks = {key: ' aria-current="page"' if key == current else "" for key in ("guides", "home")}
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#000612">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'self'; base-uri 'none'; form-action 'none'">
  <meta name="referrer" content="no-referrer">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(summary)}">
  <link rel="canonical" href="{BASE}{path}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="RattleStack">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(summary)}">
  <meta property="og:url" content="{BASE}{path}">
  <meta property="og:image" content="{BASE}assets/rattlestack.png">
  <meta name="twitter:card" content="summary">
  <link rel="icon" type="image/png" href="{root}assets/rattlestack.png">
  <link rel="stylesheet" href="{root}styles.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="masthead">
    <div class="wrap">
      <a href="{root}" class="brand"><img src="{root}assets/rattlestack.png" alt="" width="36" height="36">RattleStack</a>
      <nav aria-label="Main">
        <a href="{REGISTRY}">Packages</a>
        <a href="{root}guides/"{marks['guides']}>Guides</a>
        <a href="https://github.com/rattle-stack">GitHub</a>
      </nav>
    </div>
  </header>
  <main id="main">
{body}
  </main>
  <footer>
    <div class="wrap">
      <p>RattleStack is a community project independent of Anthropic.</p>
      <nav aria-label="Resources">
        <a href="{REGISTRY}">Package directory</a>
        <a href="{root}llms.txt">For AI agents</a>
        <a href="https://github.com/anthropics/rattle">Rattle</a>
        <a href="https://github.com/rattle-stack/registry/issues">Report an issue</a>
      </nav>
    </div>
  </footer>
</body>
</html>
"""


def guide(slug, question, summary, answer, body):
    path = f"guides/{slug}/"
    content = f"""    <div class="hero">
      <div class="wrap">
        <p class="kicker"><a href="../">Guides</a></p>
        <h1>{escape(question)}</h1>
        <p class="answer">{answer}</p>
      </div>
    </div>
    <div class="wrap prose">
{body}
    </div>"""
    return path, page(path, f"{question} · RattleStack", summary, content, "guides")


GUIDES = [
    dict(
        slug="add-a-rattle-dependency",
        question="How do I add a dependency to a Rattle project?",
        summary="Add a published Rattle library to a project by exact version and checksum, with one command or with Bazel alone.",
        answer=(f"Install the RattleStack client, then run <code>rattle-stack add ID@VERSION</code> inside the project. "
                "It previews the change to your build files and lock, and writes it when you repeat the command with "
                "<code>--apply</code>. Nothing is compiled and no package code runs."),
        body=f"""
<h2>Start a project with a library</h2>
<p>Use Python 3.11 or newer in a virtual environment. Rattle itself is not needed for these steps.</p>
{code(f'''{INSTALL}
rattle-stack search packet
rattle-stack show core-binary
rattle-stack new packets --with core-binary@{STARTER_CORE}
cd packets
rattle-stack lock --check''')}
<p><code>search</code> looks through the <a href="{REGISTRY}">package directory</a>. <code>show</code> prints the author, source, exact version and the SHA-256 of the release archive. <code>new</code> writes a Bazel project whose <code>MODULE.bazel</code> pins that archive by checksum and whose <code>rattle.lock</code> records the libraries it brings in.</p>

<h2>Add another library later</h2>
{code(f'''rattle-stack add core-text@{STARTER_CORE}
rattle-stack add core-text@{STARTER_CORE} --apply
rattle-stack why bytes''')}
<p>The first command prints a diff of <code>BUILD.bazel</code> and <code>rattle.lock</code> and example imports for <code>src/lib.rt</code>. The second writes it. <code>why</code> explains which of your selections pulled a library in.</p>

<h2>With Bazel alone</h2>
<p>In a project that already builds Rattle, put these two lines in <code>.bazelrc</code> and keep your existing Rattle toolchain override.</p>
{code(f'''common --registry={REGISTRY.rstrip("/")}
common --registry=https://bcr.bazel.build''')}
<p>Then add the dependency to the root <code>MODULE.bazel</code> and the target to your library's <code>deps</code>.</p>
{code(f'''bazel_dep(name = "rattlestack_core", version = "{CORE_VERSION}")

# in BUILD.bazel
deps = ["@rattlestack_core//binary:stack_binary"]''')}
<p>Every library's exact lines are listed in <a href="{REGISTRY}llms-full.txt">the plain-text directory</a>.</p>

<div class="note"><p><strong>What this checks.</strong> The lock and checksum make sure you build the release you reviewed. They say nothing about proofs. A proof verdict comes from building with the Rattle compiler, as in <a href="../check-rattle-proofs-without-building-the-compiler/">checking proofs without building the compiler</a>.</p></div>
"""),
    dict(
        slug="parse-a-packet-in-rattle",
        question="How do I parse a binary packet in Rattle?",
        summary="Read big-endian and little-endian fields from a byte slice in Rattle with a library whose contracts cover short input.",
        answer=("Use the <code>binary</code> library from RattleStack Core. <code>read_u16_be(bytes, cursor)</code> returns the next "
                "cursor, the value and a success flag, and its contract says the cursor does not move when the input is too short. "
                "You call it and state what your own function promises."),
        body=f"""
<h2>A length field at the front of a packet</h2>
<p>This is the file that <code>rattle-stack new packets --with core-binary@{STARTER_CORE}</code> writes to <code>src/lib.rt</code>.</p>
{code('''use stack_binary::read_u16_be;

ghost { from native.List use get_or };

/// Read a big-endian length at the front of a packet.
#[total]
pub fn packet_length(data: &[u8]) -> (usize, u16, bool)
    ensures short { length data.now < 2 → result.0 ≡ 0 × result.2 ≡ false }
    ensures empty { length data.now < 2 → result.1 ≡ 0 }
    ensures full { 2 ≤ length data.now → result.0 ≡ 2 × result.2 ≡ true }
    ensures word {
        2 ≤ length data.now →
            result.1 ≡ get_or data.now 0 0 * 256 + get_or data.now 1 0
    }
{
    read_u16_be(data, 0)
}''')}
<p>In words: with fewer than two bytes the function returns cursor 0, value 0 and <code>false</code>. With two or more it returns cursor 2, <code>true</code>, and the first byte times 256 plus the second. The compiler has to prove each <code>ensures</code> clause from the contract of <code>read_u16_be</code>, so a reader that swapped the two bytes would fail to build.</p>

<h2>What the library gives you</h2>
<ul>
  <li><strong>binary</strong> reads and writes 16-bit and 32-bit words in either byte order. A short read keeps the caller's cursor, and a short write leaves the buffer unchanged. See <a href="{CORE}/blob/v{CORE_VERSION}/binary/src/lib.rt">the contracts in its source</a>.</li>
  <li><strong>frames</strong> reads a two-byte length header and tells a split frame from an oversized or truncated one.</li>
  <li><strong>spans</strong> takes a byte range or keeps the original cursor on short input.</li>
  <li><strong>text</strong> decodes a UTF-8 scalar and finds a delimiter without reading past the field.</li>
</ul>
<p>All eighty-one libraries are in <a href="{REGISTRY}packages/">the directory</a> with their install lines.</p>

<h2>Try it</h2>
{code(f'''{INSTALL}
rattle-stack new packets --with core-binary@{STARTER_CORE}
cd packets
rattle-stack lock --check
rattle-stack check --dry-run''')}
<p>The last command prints the Bazel command for a Linux machine with the Rattle toolchain and runs nothing.</p>

<div class="note"><p><strong>What is proved.</strong> Core's <a href="{CORE}/actions/workflows/verify.yml">Linux runs</a> build every library with its proofs and run negative controls that must fail with a specific proof error. A proof covers the written contracts. It does not show that the contract asks for the right thing for your protocol, so read the clauses you rely on.</p></div>
"""),
    dict(
        slug="check-rattle-proofs-without-building-the-compiler",
        question="How do I check Rattle proofs without building the compiler?",
        summary="Run a Rattle proof build on GitHub Actions with a checksum-pinned community toolchain, from a Mac or any machine.",
        answer=("Upstream ships no binaries and its compiler takes hours to build from source. "
                "<code>rattle-stack setup</code> writes a project with a manual GitHub Actions workflow that installs a "
                "checksum-pinned community build of the toolchain, then builds your library with its proofs and runs an example."),
        body=f"""
<h2>Create the project</h2>
{code(f'''{INSTALL}
rattle-stack setup packets
cd packets
rattle-stack lock --check
rattle-stack check --dry-run''')}
<p>Setup makes no network requests and runs no compiler. It writes the library, a small example program, <code>.devcontainer/devcontainer.json</code> and <code>.github/workflows/rattle.yml</code>. The <a href="{TOOLS}/blob/main/init/SETUP.md">setup guide</a> describes each file.</p>

<h2>Run the proof build on GitHub</h2>
<ol>
  <li>Review the generated workflow, then put the project at the root of a repository you control, on its default branch.</li>
  <li>Open <strong>Actions</strong>, choose <strong>Check Rattle</strong> and press <strong>Run workflow</strong>.</li>
  <li>A green run means the library built with its proofs and the example exited with zero.</li>
</ol>
<p>The workflow has no push or pull request trigger, asks for read-only repository contents and uploads nothing. The checkout action and the toolchain installer are pinned by commit, and the installer checks the toolchain archive's SHA-256.</p>

<h2>On your own Linux machine</h2>
<p>You need x86-64 Linux with AVX2, GCC, Bazel 9.3.1 and at least 16 GiB of memory. Open the folder with <strong>Dev Containers: Reopen in Container</strong>, or set <code>RATTLE_HOME</code> to a toolchain you built, and run the command printed by <code>rattle-stack check --dry-run</code>. A container cannot add CPU features, so an Apple silicon Mac needs the GitHub route.</p>

<div class="note"><p><strong>What you are trusting.</strong> The compiler is part of what a proof rests on. This route uses <a href="https://github.com/rattle-tools/setup-rattle">a community build</a> of Anthropic's research preview, pinned by checksum. It is not built by Anthropic or by RattleStack. If that matters for your work, bootstrap the compiler from <a href="https://github.com/anthropics/rattle">upstream source</a> and point <code>RATTLE_HOME</code> at it.</p></div>
"""),
    dict(
        slug="rattle-libraries-for-coding-agents",
        question="How do I get my coding agent to use Rattle libraries?",
        summary="Give Claude Code, Codex or another coding agent a way to find published Rattle libraries before it writes and proves its own.",
        answer=("Rattle's own agent skill shows only the standard library as a dependency, so an agent writes every helper itself. "
                "Give it one of three things: an <code>AGENTS.md</code> in the project, the RattleStack plugin, or the MCP server. "
                "Each tells the agent to search the directory first."),
        body=f"""
<h2>In a new project</h2>
<p>Projects made by <code>rattle-stack new</code> and <code>rattle-stack setup</code> include an <code>AGENTS.md</code>, and a one-line <code>CLAUDE.md</code> that imports it. The file tells the agent to run <code>rattle-stack search</code> before writing a parser, to show you the preview before adding a dependency, and which commands count as evidence that a proof passed.</p>
{code(f'''{INSTALL}
rattle-stack new packets --with core-binary@{STARTER_CORE}''')}

<h2>In Claude Code</h2>
{code("/plugin install rattlestack --marketplace rattle-stack/tools")}
<p>The plugin adds a skill for finding, adding and upgrading libraries, and starts a read-only MCP server for the open project. It needs <a href="https://docs.astral.sh/uv/">uv</a> on your PATH.</p>

<h2>In any MCP client</h2>
{code(f'''uvx --with "rattle-init[mcp]=={CLIENT}" rattle-init@{CLIENT} mcp --root /path/to/project''')}
<p>The server offers ten read-only tools over stdio: search Core or a saved copy of the directory, describe a package, explain why a dependency is present, list and compare contracts, compare two releases, check a state machine and read proof goals from a compiler log. It never builds, installs or edits. Its name in the MCP Registry is <code>io.github.rattle-stack/rattlestack</code>. The <a href="{TOOLS}/blob/main/init/MCP.md">MCP guide</a> has the Codex and VS Code settings.</p>
<p>Over stdio there is no port that a website could reach. If you write a server that speaks HTTP, <a href="../protect-a-localhost-mcp-server/">protect it from websites</a>.</p>

<h2>In an existing project</h2>
<p>Add two lines to your own <code>AGENTS.md</code> or <code>CLAUDE.md</code>.</p>
{code(f'''Before writing a byte reader, parser or numeric helper in Rattle, check {REGISTRY}llms.txt
for a published library with contracts and proofs. Show me the dependency change before applying it.''')}
<p><a href="{REGISTRY}llms.txt">llms.txt</a> lists every package on one page, and <a href="{REGISTRY}llms-full.txt">llms-full.txt</a> adds each one's install lines and usage.</p>

<div class="note"><p><strong>Keep the agent honest.</strong> A library search and a lock check prove nothing about your code. Ask the agent for the exit status of a real proof build, as in <a href="../check-rattle-proofs-without-building-the-compiler/">checking proofs without building the compiler</a>.</p></div>
"""),
    dict(
        slug="cryptography-in-rattle",
        question="Which cryptography libraries exist for Rattle?",
        summary="Signatures, hashes, authenticated encryption, key derivation and X25519 with proved output, and what the proofs leave out.",
        answer=("RattleStack Core has fifty: SHA-256, SHA-512, SHA-3, BLAKE2b, BLAKE2s, HMAC and HKDF with SHA-256, SHA-384 and SHA-512, SipHash, tag comparison, ChaCha20, "
                "Poly1305, ChaCha20-Poly1305, AES-GCM, X25519, Ed25519, HPKE, minisign and SSH signature files, the X25519 part of the age file format, Argon2id, scrypt with PBKDF2, Merkle tree proofs, signed log checkpoints, Shamir's secret sharing, one-time login codes, age files with a passphrase, JSON Web Tokens, PASETO tokens, webhook signatures, HTTP message signatures, Web Bot Auth, HTTP body digests, signed COSE messages, CBOR Web Tokens, the key sets and signed tokens that go with them, stored password strings, passkey registrations and logins, ECDSA on P-256, the post-quantum ML-DSA and ML-KEM-768, and X-Wing, which joins ML-KEM-768 with X25519. Each is proved to return what its written definition says. None has been audited, "
                "so do not protect real secrets with them."),
        body=f"""<h2>Pick one</h2>
<ul>
  <li><strong>Encrypt a message:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/aead">aead</a>, ChaCha20-Poly1305 from RFC 8439. It accepts exactly the right tag and leaves a refused message unchanged. For a format that asks for AES-GCM there is <a href="{CORE}/tree/v{CORE_VERSION}/aesgcm">aesgcm</a>. It computes AES without tables, which makes it slower. <a href="../encrypt-with-aes-gcm-in-proved-code/">A guide</a> has two small programs and says how to choose the nonce.</li>
  <li><strong>Agree on a secret:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/x25519">x25519</a>, from RFC 7748. Put the result through hkdf before you use it as a key. <a href="{CORE}/tree/v{CORE_VERSION}/examples/sealed">This example</a> joins it with hkdf and aead to send one encrypted message.</li>
  <li><strong>Sign a message:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/ed25519">ed25519</a>, from RFC 8032. Its test vectors cover that a signature it makes is accepted. That is not a theorem, because it needs the mathematics of the curve.</li>
  <li><strong>Check an ECDSA signature:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/p256">p256</a>, for the curve P-256, from FIPS 186-5.</li>
  <li><strong>Make an ECDSA signature:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/p256sign">p256sign</a>, for the same curve, as ES256 tokens need it. It is proved that p256 accepts every signature that it makes. Use a secret for nothing else.</li>
  <li><strong>Agree on a secret with P-256:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/p256dh">p256dh</a>, for protocols that ask for this curve. It is proved that both sides get the same secret. Put it through hkdf before you use it as a key.</li>
  <li><strong>Send a browser notification:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/webpush">webpush</a>, the encrypted message of RFC 8291 and the signed token of RFC 8292. <a href="../send-a-web-push-message-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Check a post-quantum signature:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/mldsa">mldsa</a>, all three sizes of ML-DSA from FIPS 204. It does not sign. <a href="../check-a-post-quantum-signature-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Agree on a secret that a quantum computer should not find:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/xwing">xwing</a> runs X25519 and ML-KEM-768 together. It follows version 11 of an Internet-Draft that may still change. <a href="{CORE}/tree/v{CORE_VERSION}/mlkem">mlkem</a> is ML-KEM-768 alone, from FIPS 203. You bring fresh random bytes for both. <a href="../agree-on-a-post-quantum-secret-with-proved-code/">A guide</a> has the three steps.</li>
  <li><strong>Derive keys:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/hkdf">hkdf</a>, from RFC 5869.</li>
  <li><strong>Turn a password into a key or a stored hash:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/argon2">argon2</a>, Argon2id from RFC 9106, or <a href="{CORE}/tree/v{CORE_VERSION}/scrypt">scrypt</a>, from RFC 7914, with PBKDF2-HMAC-SHA-256.</li>
  <li><strong>Store and check a login password:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/phc">phc</a>, the <code>$argon2id$</code> strings that the Argon2 reference program writes. It refuses a string that costs more than your limits.</li>
  <li><strong>Check a JSON Web Token:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/jwt">jwt</a>, for HS256, Ed25519 and ES256. It checks the signature, the header, the dates, the issuer and the audience. <a href="{CORE}/tree/v{CORE_VERSION}/jws">jws</a> makes tokens and checks signatures alone, and <a href="{CORE}/tree/v{CORE_VERSION}/jwk">jwk</a> finds the public key in a login server's key set. <a href="../check-a-json-web-token-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Make or check a PASETO token:</strong> <a href="{CORE}/tree/v0.18.0/paseto">paseto</a>, for <code>v4.public</code> and <code>v4.local</code>. It does not read the claims, so expiry, audience and issuer stay with your program. You bring 32 fresh random bytes for every <code>v4.local</code> token. <a href="../make-and-check-paseto-tokens-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Check a webhook:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/webhook">webhook</a>, for the signatures of GitHub, Stripe and Standard Webhooks with a shared secret. It does not stop replays. <a href="../check-a-webhook-signature-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Check which bot or agent sent a request:</strong> <a href="{CORE}/tree/v0.20.0/botauth">botauth</a>, for Web Bot Auth, in the forms that OpenAI and Google document. Your server fetches the keys and remembers nonces. <a href="../check-a-web-bot-auth-signature-with-proved-code/">A guide</a> has a small program.</li>
  <li><strong>Check or make another HTTP signature:</strong> <a href="{CORE}/tree/v0.20.0/httpsig">httpsig</a>, from RFC 9421 with Ed25519. It does not read HTTP, find keys or stop replays.</li>
  <li><strong>Check that a body fits its <code>Content-Digest</code>:</strong> <a href="{CORE}/tree/v0.20.0/digest">digest</a>, from RFC 9530. A signature covers the body only through that header.</li>
  <li><strong>Sign or check a COSE message:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/cose">cose</a>, for COSE_Sign1 from RFC 9052 with Ed25519 or ECDSA on P-256. It takes only deterministic CBOR.</li>
  <li><strong>Make or check a CBOR Web Token:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/cwt">cwt</a>, from RFC 8392, with Ed25519 or ECDSA on P-256. It checks the dates, the issuer and the audience. What it makes is proved to be accepted. It takes only deterministic CBOR too, so try it with the tokens of your issuer.</li>
  <li><strong>Check redirect URIs and PKCE in a login server:</strong> <a href="{CORE}/tree/v0.25.0/codeflow">codeflow</a>, from RFC 9700, RFC 8252 and RFC 7636. Codes, clients and the login itself stay with your server. <a href="../check-oauth-redirect-uris-and-pkce/">A guide</a> has the same checks in Python and Node.js too.</li>
  <li><strong>Find the login server of an MCP server:</strong> <a href="{CORE}/tree/v0.26.0/mcpmeta">mcpmeta</a>, from RFC 9728, RFC 8414 and RFC 9207, for the client. It reads the 401 answer and checks the metadata and <code>iss</code>. It fetches and stores nothing. <a href="../find-the-authorization-server-of-an-mcp-server/">A guide</a> has the same checks in Python and Node.js too.</li>
  <li><strong>Make a stolen token useless:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/dpop">dpop</a>, the server's check of a DPoP proof from RFC 9449. You bring a store that remembers the proofs. <a href="../check-a-dpop-proof-on-your-server/">A guide</a> has the same checks in Python and Node.js too.</li>
  <li><strong>Check a passkey login:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/passkey">passkey</a>, from the WebAuthn standard, for keys on P-256 and Ed25519. <a href="{CORE}/tree/v{CORE_VERSION}/enroll">enroll</a> checks the registration before it, and <a href="{CORE}/tree/v{CORE_VERSION}/attest">attest</a> one that the passkey has signed itself. <a href="../check-a-passkey-login-with-proved-code/">A guide</a> says which steps stay with your server.</li>
  <li><strong>Check a login code:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/otp">otp</a>, the codes of authenticator apps, from RFC 4226 and RFC 6238. It never accepts the same time step twice. <a href="{CORE}/tree/v{CORE_VERSION}/base32">base32</a> reads the secret that a person typed.</li>
  <li><strong>Encrypt to somebody's public key:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/hpke">hpke</a> with X25519, or <a href="{CORE}/tree/v{CORE_VERSION}/hpkep256">hpkep256</a> with P-256, from RFC 9180. You bring fresh random bytes for every message.</li>
  <li><strong>Lock a file with a passphrase:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/agepass">agepass</a>, for the age format. What it writes is proved to open again with the same passphrase. Two finished commands <a href="{CORE}/tree/v{CORE_VERSION}/examples/age_passphrase_encrypt">lock</a> and <a href="{CORE}/tree/v{CORE_VERSION}/examples/age_passphrase_decrypt">open</a> files.</li>
  <li><strong>Split a key among people:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/shamir">shamir</a>. Any k shares give it back. <a href="../split-a-secret-with-proved-code/">A guide</a> says what is proved about fewer.</li>
  <li><strong>Check a public log:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/merkle">merkle</a>, for the trees of RFC 9162 that Certificate Transparency uses. <a href="{CORE}/tree/v{CORE_VERSION}/checkpoint">checkpoint</a> checks the log's signature too, and is tested on an entry of Go's checksum database. The command <a href="{CORE}/tree/v{CORE_VERSION}/examples/log_check">log_check</a> does both for one entry. <a href="../check-that-an-entry-is-in-a-public-log/">A guide</a> checks a real one.</li>
  <li><strong>Hash:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/sha256">sha256</a> or <a href="{CORE}/tree/v{CORE_VERSION}/sha512">sha512</a>, from FIPS 180-4, <a href="{CORE}/tree/v{CORE_VERSION}/sha3">sha3</a>, from FIPS 202, or <a href="{CORE}/tree/v{CORE_VERSION}/blake2b">blake2b</a> and <a href="{CORE}/tree/v{CORE_VERSION}/blake2s">blake2s</a>, from RFC 7693.</li>
  <li><strong>Check or sign a download:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/minisig">minisig</a>, for minisign keys and signature files. Guides show the finished commands that <a href="../check-a-signed-download-with-proved-code/">check</a> and <a href="../sign-a-file-with-proved-code/">sign</a>.</li>
  <li><strong>Check a signed git commit:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/sshsig">sshsig</a>, for SSH signatures by Ed25519 keys. <a href="../check-an-ssh-signature-with-proved-code/">A guide</a> shows the finished command.</li>
  <li><strong>Open or write an age file:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/age">age</a>. Guides show the finished commands that <a href="../decrypt-an-age-file-with-proved-code/">decrypt</a> and <a href="../encrypt-a-file-with-proved-code/">encrypt</a>.</li>
  <li><strong>Authenticate without encrypting:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/hmac">hmac</a>, from RFC 2104. Compare tags with <a href="{CORE}/tree/v{CORE_VERSION}/tagcmp">tagcmp</a>.</li>
  <li><strong>Protect a hash table from chosen keys:</strong> <a href="{CORE}/tree/v{CORE_VERSION}/siphash">siphash</a>.</li>
</ul>

<h2>Try it</h2>
{code(f'''{INSTALL}
rattle-stack setup sealed --with aead --with x25519
cd sealed
rattle-stack lock --check
rattle-stack check --dry-run''')}
<p>The last command previews a build. The proofs are checked when you run it without <code>--dry-run</code> on Linux with a Rattle toolchain.</p>

<h2>What is proved</h2>
<p>Each library carries a definition written from its standard, and the compiler proves that the function returns exactly that for every input its contract accepts. The definitions are also compared with independent Python models and published test vectors.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Timing.</strong> Correct code can still reveal a key through how long it takes. The <a href="{CORE}/tree/main/timing">timing test</a> runs each compiled library with six secrets and fails if an instruction address or a memory address depends on them, or if a division runs. It leaves out minisig and sshsig, whose signers check their own public signature, and the parser of age identities, whose steps depend on the key. It also leaves out argon2id and scrypt themselves, and phc and agepass, which call them. Argon2id and scrypt read memory at places that depend on the password by design. Nothing in checkpoint, p256, mldsa, passkey or enroll is secret, so they are not in the test. For mlkem and xwing it varies the random bytes and not the seed, because the public matrix is made from the seed and reading it takes a time that depends on it. Of jws it covers HS256, and jwt hands its key straight to jws. Hex, Base32 and Base64 are in it too, in both directions. It is a test of one build, not a proof.</li>
  <li><strong>Security.</strong> No theorem says that a cipher is hard to break or that a hash has no collisions. The one exception is shamir: its theorem is about secrecy, if the random bytes are good.</li>
  <li><strong>Your protocol.</strong> Nonces, who owns a public key and where random bytes come from are up to the caller.</li>
</ul>""",
    ),
    dict(
        slug="split-a-secret-with-proved-code",
        question="Can a proof show that secret sharing keeps the secret?",
        summary="Shamir's secret sharing in Rattle: any k shares give the secret back, and fewer fit every possible secret equally well.",
        answer=("Yes, if the random bytes are good. Core's shamir library is proved for every k: any k shares give the secret back, and with fewer, "
                "every possible secret fits the shares, each with exactly one choice of the random bytes. The library has not been audited."),
        body=f"""<h2>Split and join</h2>
<p>Shamir's method hides each byte of the secret as the value at 0 of a random polynomial. A share is the value at another point. This splits a 16-byte secret so that any 3 shares are enough:</p>
{code("""use stack_shamir::{combine, share};

// random holds (3 - 1) * 16 = 32 fresh random bytes, used for this secret only.
let ok = share(&secret, &random, 3, 1, &mut first);
let ok = share(&secret, &random, 3, 2, &mut second);
let ok = share(&secret, &random, 3, 7, &mut third);

// The points, and the shares one after the other.
let ok = combine(&[1, 2, 7], &rows, &mut secret_again);""")}
<p>HashiCorp Vault stores the same bytes, with the point at the end of each share.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Enough shares work.</strong> For every threshold k and every secret, any k or more shares from different points give the secret back.</li>
  <li><strong>Fewer say nothing.</strong> Take any k - 1 points and any bytes as the shares there. For every secret of that length, exactly one list of random bytes gives those shares. So whoever holds k - 1 shares can't rule out a single secret.</li>
</ul>
<p>Most proofs about cryptography show that code follows a standard. This one is about secrecy, and it holds against any amount of computing power. The <a href="{CORE}/blob/v{CORE_VERSION}/shamir/lemmas/Secrecy.antt">theorem is called <code>perfect-secrecy</code></a>.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>The random bytes.</strong> They must be uniform, independent, secret and used once. No contract can check that. With predictable bytes, one share gives the secret away.</li>
  <li><strong>The step to probabilities.</strong> The theorem counts the lists of random bytes. That equal counts mean equal chances is the usual argument, and it is not written in the proof.</li>
  <li><strong>Wrong shares.</strong> If a share is damaged, or too few are joined, <code>combine</code> gives some other bytes and no error. Keep a hash or a tag with the secret.</li>
  <li><strong>Timing and memory.</strong> A <a href="{CORE}/tree/v{CORE_VERSION}/timing">test</a> compares the compiled steps for six secrets. Nothing erases copies of the secret.</li>
</ul>
<p>Nobody has audited the library. Do not protect real secrets with it. Its <a href="{CORE}/tree/v{CORE_VERSION}/shamir">page</a> has every contract.</p>""",
    ),
    dict(
        slug="check-an-ssh-signature-with-proved-code",
        question="Can I check a signed git commit with proved code?",
        summary="A command that checks SSH signatures of files and git commits, with a proof about the whole program.",
        answer=("Yes, on x86-64 Linux, if it was signed with an ssh-ed25519 key. RattleStack's ssh_verify exits with 0 only if the signature is "
                "right for the bytes that it read, the key and the namespace. That is proved for the whole program. It has not been audited."),
        body=f"""<h2>Get it</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/ssh_verify-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x ssh_verify-x86_64-linux""")}

<h2>Check a file</h2>
<p>Sign a file with OpenSSH, then check it. The three arguments are the line of the public key, the namespace and the text of the signature.</p>
{code("""ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n file notes.txt
./ssh_verify-x86_64-linux "$(cat ~/.ssh/id_ed25519.pub)" file "$(cat notes.txt.sig)" < notes.txt
echo $?   # 0 if the signature is right""")}

<h2>Check a git commit</h2>
<p>Git signs the commit without its <code>gpgsig</code> header, in the namespace <code>git</code>. These lines take the two apart for the commit <code>HEAD</code>. They need <code>perl</code>. Put the line of the signer's public key in <code>signer.pub</code>.</p>
{code(r"""commit=$(git rev-parse HEAD)
header='\\A((?:.+\\n)*?)gpgsig (.*\\n(?: .*\\n)*)'
signature=$(git cat-file commit "$commit" |
  perl -0777 -ne "if (/$header/) { \\$s = \\$2; \\$s =~ s/^ //mg; print \\$s }")
git cat-file commit "$commit" | perl -0777 -pe "s/$header/\\$1/" |
  ./ssh_verify-x86_64-linux "$(cat signer.pub)" git "$signature" """.replace("\\\\", "\\").rstrip())}

<h2>What is proved</h2>
<ul>
  <li><strong>Exit code 0:</strong> All of standard input was read and no read failed. The third argument is a signature of exactly those bytes, by that key, for that namespace.</li>
  <li><strong>Exit code 1:</strong> All of it was read, and the signature is not right.</li>
  <li><strong>Codes 2 to 5</strong> mean wrong arguments, a failed read, a line that is no Ed25519 key, or a namespace of the wrong length. Each comes with a message.</li>
</ul>

<h2>What is not proved</h2>
<ul>
  <li><strong>Whose key it is.</strong> Get the public key from a place you trust.</li>
  <li><strong>The shell lines.</strong> They are tested against <code>git verify-commit</code>, and the proof does not cover them.</li>
  <li><strong>What the commit contains.</strong> The signature covers the commit object, which names its files and parents by hash. Nothing here looks at those.</li>
  <li><strong>That Ed25519 is hard to forge.</strong> The proof is about the code.</li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/sshsig#what-is-accepted">library's page</a> lists each case where its answer differs from <code>ssh-keygen</code>. Nobody has audited the program.</p>""",
    ),
    dict(
        slug="check-a-json-web-token-with-proved-code",
        question="How do I check a JSON Web Token with proved code?",
        summary="What has to be checked in a JWT, the well-known mistakes, and a small program in Rattle that refuses them.",
        answer=("Call <code>verify_ed25519</code>, <code>verify_es256</code> or <code>verify_hs256</code> from RattleStack Core's jwt library with the issuer and audience "
                "that you expect. It is proved to accept a token exactly if the signature, the header, the dates, the issuer and the audience "
                "are right by its written definition. It has not been audited, so do not protect real secrets with it."),
        body=f"""<h2>What has to be checked</h2>
<p>A signed token is three pieces of base64url text with dots between them: a header, a payload with the claims, and a signature. The rules are in <a href="https://www.rfc-editor.org/rfc/rfc7519">RFC 7519</a>, and <a href="https://www.rfc-editor.org/rfc/rfc8725">RFC 8725</a> lists what goes wrong in practice.</p>
<ol>
  <li><strong>The signature</strong>, with your key and the algorithm that you chose.</li>
  <li><strong>The header:</strong> it names that algorithm, and it asks for no extension that you do not know.</li>
  <li><strong>The dates:</strong> now is before <code>exp</code>, and not before <code>nbf</code>.</li>
  <li><strong>Who it is from and for:</strong> <code>iss</code> is the server that you trust, and <code>aud</code> names your service.</li>
</ol>

<h2>A small program</h2>
<p>It takes a token as its argument and accepts it only from one login server, for one service. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. This is <code>src/main.rt</code>:</p>
{code("""//! token_check TOKEN

use stack_jwt::{Claims, Policy, verify_ed25519};
use std::time::UNIX_EPOCH;

ghost { use Rattle.stack_jwt.types as jwt };

/// The public key of the login server. This one is a test key: put yours here.
const LOGIN_KEY: [u8; 32] = [
    0xf5, 0xcf, 0xa8, 0x56, 0xd0, 0x28, 0x7a, 0xc3, 0x52, 0xf6, 0x06, 0x14, 0xd1, 0x5f, 0x0a, 0x4b,
    0xce, 0xd4, 0x8e, 0x69, 0x08, 0xf2, 0x32, 0x23, 0x09, 0x66, 0xae, 0xb7, 0x8c, 0x11, 0x4c, 0x86,
];

/// The claims of a token that the login server signed for this service and that has not expired.
#[total]
fn admit(token: &[u8], now: u64, out: &mut [u8]) -> Option<Claims>
    ensures live {
        (claims : jwt.Claims) → result ≡ Some claims
            → (date : ℕ) × (claims.expires ≡ Some date) × (now < date)
    }
{
    let policy = Policy::new(Some(b"https://login.example"), Some(b"my-api"));
    match verify_ed25519(&LOGIN_KEY, token, &policy, now, out) {
        Ok(claims) => Some(claims),
        Err(_) => None,
    }
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next_bytes() else { return 2; };
    let Some(token) = arguments.next_bytes() else { return 2; };
    let Ok(time) = UNIX_EPOCH.try_elapsed() else { return 2; };
    let mut payload = [0u8; 2048];
    match admit(token, time.as_secs(), &mut payload) {
        Some(claims) => {
            println!("accepted, {} bytes of claims", claims.length);
            0
        }
        None => {
            println!("refused");
            1
        }
    }
}""")}
<p><code>Policy::new</code> demands an <code>exp</code> and allows no leeway between clocks. The <code>ensures</code> clause says that whatever <code>admit</code> lets in has a date that is still to come. We set <code>expiry_required</code> to false to see what happens, and the prover refused the program.</p>
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "token_check",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//jwt:stack_jwt",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}

<h2>Try it</h2>
<p>The first token is signed with the test key and runs out in the year 2100. The second has the same claims, the algorithm <code>none</code> and no signature.</p>
{code("""GOOD=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2xvZ2luLmV4YW1wbGUiLCJhdWQiOiJteS1hcGkiLCJzdWIiOiJhZGEiLCJleHAiOjQxMDI0NDQ4MDB9.ZFQup8cdG-zOHD2kZ1jWSFJ8id-7bgwF1T4NC2Kq8pcjVo94wC90WqMsHctbmdMb_18XQdLr6OoJ-ZD-hTpJAg
NONE=eyJhbGciOiJub25lIn0.eyJpc3MiOiJodHRwczovL2xvZ2luLmV4YW1wbGUiLCJhdWQiOiJteS1hcGkiLCJzdWIiOiJhZGEiLCJleHAiOjQxMDI0NDQ4MDB9.
./token_check "$GOOD"
./token_check "$NONE"
""")}
<p>It prints:</p>
{code("""accepted, 75 bytes of claims
refused""")}
<p>The exit codes are 0 and 1. <code>verify_ed25519</code> returns the reason for a refusal, for your own log. Tell the sender only that the token was refused.</p>
<p>For ES256, call <code>verify_es256(public_key, token, &amp;policy, now, out)</code>. The public key has 64 bytes, x and then y.</p>
<p>For HS256, call <code>verify_hs256(key, token, &amp;policy, now, out)</code>. The key is shared with the server that makes the tokens and has at least 32 bytes.</p>

<h2>Which mistakes this rules out</h2>
<p>The contract says that a token is accepted exactly if a <a href="{CORE}/blob/v{CORE_VERSION}/jwt/specs/Defs.antt">written definition</a> holds and its payload fits in <code>out</code>. The names in brackets are the lines of the definition that such a token breaks.</p>
<ul>
  <li><strong><code>"alg":"none"</code></strong> (<code>signed</code>, <code>alg</code>). There is no such algorithm here. A token without a right signature is refused.</li>
  <li><strong>Algorithm confusion</strong> (<code>signed</code>, <code>alg</code>). An attacker uses your public key as the key of an HS256 token. The function that you call decides the algorithm, never the token, and <code>verify_ed25519</code> accepts only Ed25519 signatures. Never call <code>verify_hs256</code> with a public key. The library cannot tell.</li>
  <li><strong>No <code>exp</code>, or an old one</strong> (<code>has_expiry</code>, <code>unexpired</code>). <code>Policy::new</code> demands the claim. You can turn that off.</li>
  <li><strong>A token for another service</strong> (<code>audience</code>). If your policy names an audience, <code>aud</code> has to name it, alone or in a list. If it names none, every token with an <code>aud</code> is refused.</li>
  <li><strong>An unknown extension</strong> (<code>crit</code>). The library knows none, so it refuses every token with <code>crit</code>.</li>
  <li><strong>A name that occurs twice</strong> (<code>names</code>, <code>typed</code>). Two programs could read different values. All names in the header have to differ, also after escapes such as <code>\\u0061</code> are read. The seven registered claims may occur only once. Your own claims are not checked for this.</li>
</ul>
<p>The issuer is checked only if your policy names one. With <code>None</code>, every issuer passes.</p>

<h2>What it does not do</h2>
<ul>
  <li><strong>RSA, and most of ECDSA.</strong> Tokens with RS256, PS256 or ES384 are refused.</li>
  <li><strong>Encrypted tokens (JWE).</strong></li>
  <li><strong>Fetching keys.</strong> <code>key_id</code> reads the <code>kid</code> of a token so that you can pick a key. Anyone can have written it. <a href="{CORE}/tree/v{CORE_VERSION}/jwk">jwk</a> finds the key with that id in a key set that you fetched.</li>
  <li><strong>Replay.</strong> Nothing remembers a <code>jti</code>, so a token can be used again until it expires.</li>
  <li><strong>Giving out tokens.</strong> A login server does that. <a href="../check-oauth-redirect-uris-and-pkce/">Another guide</a> shows two checks that it needs.</li>
  <li><strong>Who sends the token.</strong> Everybody who has it can use it. To tie it to a key of the client, <a href="../check-a-dpop-proof-on-your-server/">check a DPoP proof</a> too.</li>
  <li><strong>Your own claims.</strong> After <code>Ok</code>, the payload is at the start of <code>out</code>. Read it with Core's <a href="{CORE}/tree/v{CORE_VERSION}/json">json</a> library.</li>
  <li><strong>Some unusual tokens.</strong> A header of more than 1024 bytes and a date with a fraction are refused, though RFC 7519 allows them.</li>
</ul>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That HMAC, Ed25519 and ECDSA are hard to forge is an assumption.</li>
  <li><strong>Timing.</strong> The proofs cover the output, not how long it takes.</li>
  <li><strong>The clock.</strong> The library believes the time that you give it.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the library. Its <a href="{CORE}/tree/v{CORE_VERSION}/jwt">page</a> has every rule and every reason for a refusal.</p>""",
    ),
    dict(
        slug="check-a-webhook-signature-with-proved-code",
        question="How do I check a webhook signature (GitHub, Stripe, Standard Webhooks) with proved code?",
        summary="A small Rattle program that checks a GitHub webhook, the calls for Stripe and Standard Webhooks, and what your server still has to do.",
        answer=("Call <code>verify_github</code>, <code>verify_stripe</code> or <code>verify_standard</code> from RattleStack Core's webhook library "
                "with the raw bytes of the body. Each is proved to accept a webhook exactly if its signature, and its time where one is signed, "
                "are right by a written definition. It does not stop replays. It has not been audited, so do not protect real secrets with it."),
        body=f"""<h2>Use the raw body</h2>
<p>A webhook is an HTTP request that another service sends to your server. The sender signs it with a secret that you both know, and puts the signature in a header. All three schemes here use HMAC with SHA-256.</p>
<p><strong>Pass the bytes of the body as they came, before anything parses them.</strong> If a framework reads the JSON and writes it again, one changed space is enough, and the right signature no longer fits.</p>

<h2>A small program</h2>
<p>It checks a webhook from GitHub. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.17.0. This is <code>src/main.rt</code>:</p>
{code("""//! webhook_check SECRET HEADER BODY
//!
//! HEADER is the value of X-Hub-Signature-256. BODY is the path of a file with the raw body.

use stack_webhook::verify_github;

ghost { from Rattle.stack_hex.specs.Defs use encode as hex };
ghost { from Rattle.stack_hmac.specs.Defs use hmac };
ghost { from Rattle.stack_webhook.specs.Defs use GithubRight };
ghost { from text.TextBytes use bytes };

/// Whether the header is GitHub's signature of this body, made with this secret.
#[total]
fn signed(secret: &[u8], header: &[u8], body: &[u8]) -> bool
    ensures yes { result ≡ true → header.now ≡ bytes "sha256=" ++ hex (hmac secret.now body.now) }
    ensures no { result ≡ false → GithubRight secret.now header.now body.now → ⊥ }
{
    verify_github(secret, header, body).is_ok()
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next_bytes() else { return 2; };
    let Some(secret) = arguments.next_bytes() else { return 2; };
    let Some(header) = arguments.next_bytes() else { return 2; };
    let Some(path) = arguments.next_bytes() else { return 2; };
    let Ok(path) = std::str::from_utf8(path) else { return 2; };
    let Ok(body) = std::fs::read(path) else { return 2; };
    if signed(secret, header, &body) {
        println!("accepted");
        0
    } else {
        println!("refused");
        1
    }
}""")}
<p>The <code>yes</code> clause says what acceptance means: the header is <code>sha256=</code> and the HMAC of this body with this secret, in hexadecimal. The <code>no</code> clause says that a right webhook is never refused. <code>GithubRight</code> is the same condition, with a secret that is not empty. <code>main</code> has no contract. We changed the check to look only at the length and first letter of the header, and the prover refused the program.</p>
<p>This is <code>BUILD.bazel</code>. The contract names <code>hex</code> and <code>hmac</code>, so they are listed too:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "webhook_check",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//hex:stack_hex",
        "@rattlestack_core//hmac:stack_hmac",
        "@rattlestack_core//webhook:stack_webhook",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}

<h2>Try it</h2>
<p>The secret, the body and the signature are the example in GitHub's <a href="https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries">Validating webhook deliveries</a>, by GitHub, Inc. and contributors, under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The second body is ours, with the last character changed.</p>
{code("""HEADER=sha256=757107ea0eb2509fc211221cce984b8a37570b6d7586c22c46f4379c8b043e17
printf 'Hello, World!' > body
./webhook_check "It's a Secret to Everybody" "$HEADER" body
echo $?
printf 'Hello, World?' > changed
./webhook_check "It's a Secret to Everybody" "$HEADER" changed
echo $?""")}
<p>It prints:</p>
{code("""accepted
0
refused
1""")}
<p>The program exits with 0 for a right webhook, 1 for a refused one, and 2 if an argument is missing or the file cannot be read. The secret is an argument only to keep the example short. A server should read it from where it keeps its secrets.</p>

<h2>Stripe and Standard Webhooks</h2>
<p>These two sign a time as well, so you pass <code>now</code> from a clock that you trust. Both functions are proved to let in only a time that is at most 300 seconds off, in either direction.</p>
{code("""use stack_webhook::{TOLERANCE, verify_standard, verify_stripe};

/// Stripe. `header` is the value of Stripe-Signature, and `now` is in seconds since 1970.
#[total]
pub fn from_stripe(secret: &[u8], header: &[u8], body: &[u8], now: u64) -> Option<u64>
    ensures recent { (time : ℕ) → result ≡ Some time → (now ≤ time + 300) × (time ≤ now + 300) }
{
    verify_stripe(secret, header, body, now, TOLERANCE).ok()
}

/// Standard Webhooks, with the headers webhook-id, webhook-timestamp and webhook-signature.
#[total]
pub fn from_standard(
    secret: &[u8], id: &[u8], timestamp: &[u8], signatures: &[u8], body: &[u8], now: u64,
) -> Option<u64>
    ensures recent { (time : ℕ) → result ≡ Some time → (now ≤ time + 300) × (time ≤ now + 300) }
{
    verify_standard(secret, id, timestamp, signatures, body, now, TOLERANCE).ok()
}""")}
<p>The Stripe secret is used as it is, with its <code>whsec_</code>. The Standard Webhooks secret is <code>whsec_</code> and Base64, and the library decodes it.</p>

<h2>Which mistakes the contract rules out</h2>
<ul>
  <li><strong>Accepting SHA-1, or the wrong header.</strong> GitHub also sends the older <code>X-Hub-Signature</code>, which starts with <code>sha1=</code>. That value is refused.</li>
  <li><strong>No check of the age.</strong> For Stripe and Standard Webhooks, <code>Ok</code> means that the signed time is within your tolerance.</li>
  <li><strong>An empty secret.</strong> Anyone could sign with it, so it is refused.</li>
</ul>

<h2>What stays with your server</h2>
<ul>
  <li><strong>Replays.</strong> The library remembers nothing. Keep the ids that you have handled, and do not handle one twice: <code>webhook-id</code> or the <code>id</code> in a Stripe event, for at least twice the tolerance, and <code>X-GitHub-Delivery</code> for GitHub.</li>
  <li><strong>Old webhooks from GitHub.</strong> GitHub signs no time, so an old webhook stays right forever. <code>X-GitHub-Delivery</code> is not signed either, so somebody who replays a body can change it.</li>
  <li><strong>Headers that are not signed.</strong> <code>X-GitHub-Event</code> names the event, but the signature covers only the body. Do not trust it more than the connection.</li>
</ul>

<h2>Strict choices that may surprise you</h2>
<ul>
  <li><strong>GitHub:</strong> the hexadecimal digits have to be small letters, as GitHub writes them.</li>
  <li><strong>Times:</strong> only plain digits. <code>1614265330.5</code> is refused.</li>
  <li><strong>Stripe:</strong> exactly one field starts with <code>t=</code>. With two, Stripe's own libraries take one of them.</li>
  <li><strong>Standard Webhooks:</strong> the secret needs its <code>whsec_</code> and its Base64 padding, and stands for 24 to 64 bytes. The id has no dot. The signatures have exactly one space between them. Only <code>v1</code> is checked, so a list with only the public-key version <code>v2a</code> is refused.</li>
</ul>
<p>Each function returns the reason for a refusal, for your own log. Tell the sender only that the webhook was refused.</p>

<h2>What is proved</h2>
<p>Each function accepts a webhook exactly if a <a href="{CORE}/blob/v0.18.0/webhook/specs/Defs.antt">written definition</a> of its scheme holds, for every input. None of them can panic.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That HMAC is hard to forge is an assumption.</li>
  <li><strong>Timing.</strong> The proofs cover the answer, not how long it takes. A <a href="{CORE}/tree/v0.18.0/timing">test</a> compares the jumps and memory addresses of one build with six secrets.</li>
  <li><strong>That the definition fits what the services do.</strong> The tests have published signatures of all three schemes.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the library. Its <a href="{CORE}/tree/v0.18.0/webhook">page</a> has every rule and every contract.</p>""",
    ),
    dict(
        slug="check-a-web-bot-auth-signature-with-proved-code",
        question="How do I verify the signature of ChatGPT's agent or another bot (Web Bot Auth)?",
        summary="What the Signature-Agent header says, who sends it, and a small proved program that verifies a Web Bot Auth signature or says why not.",
        answer=("To verify which bot or AI agent sent a request, read the address in its <code>Signature-Agent</code> header, get the public keys from that address, and check the request's signature with them. "
                "For ChatGPT's agent the header is <code>\"https://chatgpt.com\"</code>, and the keys are at <code>https://chatgpt.com/.well-known/http-message-signatures-directory</code>. "
                "The signature has to cover your host and the <code>Signature-Agent</code> header. A name in <code>User-Agent</code> proves nothing, because anybody can write it. "
                "The program below does the check with <code>botauth</code> from RattleStack Core. Your server fetches the keys and remembers nonces."),
        body=f"""<h2>What the three headers look like</h2>
<p>This is the example from <a href="https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-01">the draft of Web Bot Auth</a>, appendix E.2.2. It was signed for the host <code>example.com</code>:</p>
{code("""Signature-Agent: "https://signature-agent.test"
Signature-Input: sig2=("@authority" "signature-agent");created=1735689600;keyid="poqkLGiymh_W0uP6PZFw-dvez3QJT5SolqXBCW38r0U";alg="ed25519";expires=1735693200;nonce="e8N7S2MFd/qrd6T2R3tdfAuuANngKI7LFtKYI/vowzk4lAZYadIX6wW25MwG7DCT9RUKAJ0qVkU0mEeLElW1qg==";tag="web-bot-auth"
Signature: sig2=:jdq0SqOwHdyHr9+r5jw3iYZH6aNGKijYp/EstF4RQTQdi5N5YYKrD+mCT1HA1nZDsi6nJKuHxUi/5Syp3rLWBA==:""")}
<ul>
  <li><strong><code>Signature-Agent</code></strong> says whose request it is, by the address of its keys. Anybody can write this.</li>
  <li><strong><code>Signature-Input</code></strong> lists what was signed, when, and with which key. <code>@authority</code> is the host that the request is for. <code>keyid</code> is a hash of the public key.</li>
  <li><strong><code>Signature</code></strong> has the signature itself, by <a href="https://www.rfc-editor.org/rfc/rfc9421">RFC 9421</a>.</li>
</ul>
<p><code>sig2</code> is a label that joins the headers. It has no other meaning.</p>

<h2>Who sends which form</h2>
<p><code>Signature-Agent</code> has changed over time, so there are three forms. We read these pages on 2 January 2027:</p>
<ul>
  <li><strong>One string:</strong> <code>"https://chatgpt.com"</code>. This is what <a href="https://developers.openai.com/commerce/agent-access">OpenAI</a> documents for requests from its cloud browser. Its page says that this is not about its web crawlers. The quotes belong to the value. <a href="https://developers.cloudflare.com/bots/reference/bot-verification/web-bot-auth/">Cloudflare</a> takes only this form, so a bot that wants to pass there has to send it.</li>
  <li><strong>A label and a host:</strong> <code>g="https://agent.bot.goog"</code>. This is what <a href="https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth">Google</a> documents for <code>Google-Agent</code>. Google calls it experimental and signs only some of the requests.</li>
  <li><strong>A label and a full address:</strong> <code>sig1="https://signature-agent.test/jwks.json"</code>. This example is from section 5.5 of the draft of October 2026. We found no company that documents it for its own bot.</li>
</ul>
<p>In the first two forms, the keys are at the fixed path <code>/.well-known/http-message-signatures-directory</code> on that host. In the third, they are at the address itself.</p>
<p>The browser of <a href="https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/browser-web-bot-auth.html">Amazon Bedrock AgentCore</a> can send the three headers too, if its user turns that on. Its page does not show the value of <code>Signature-Agent</code>.</p>

<h2>A complete program</h2>
<p>First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <code>botauth</code> is in Core from version 0.20.0. The function <code>admit</code> is the part for your server. The rest makes it a command that you can try. This is <code>src/main.rt</code>:</p>
{code("""//! bot_check HOST PLACE KEYS METHOD AUTHORITY PATH QUERY AGENT INPUT SIGNATURE NOW
//!
//! KEYS is a file with the key directory that you fetched from https://, then HOST, then PLACE. NOW is the time in
//! seconds since 1970. The others are texts from the request.

use stack_botauth::{Directory, Forms, Refusal, check, claim};
use stack_httpsig::{Component, Refusal as Flaw, label_at};

ghost { from Rattle.stack_botauth.specs.Defs use KeyFor, covered, host_at, name_of, path_at };
ghost { from Rattle.stack_ed25519.specs.Defs use verify as right_signature };
ghost { from Rattle.stack_httpsig.specs.Defs use InTime, Says, Unexpired, among, base_of, signature_of, value_at };
ghost { from Rattle.stack_httpsig.specs.Defs use value_of };
ghost { from Rattle.stack_httpsig.types use Component as Part, Parameters };
ghost { from text.TextBytes use bytes };

/// The parts of one request, as the server will use them.
#[derive(Clone, Copy)]
pub struct Request<'a> {
    pub method: &'a [u8],
    pub authority: &'a [u8],
    pub path: &'a [u8],
    /// With the question mark, and `?` alone if there is no query.
    pub query: &'a [u8],
    /// The headers Signature-Agent, Signature-Input and Signature.
    pub agent: &'a [u8],
    pub input: &'a [u8],
    pub signature: &'a [u8],
}

/// A request that was let in. It is from the agent of the directory. Each `true` says that the agent signed this part too.
#[derive(Clone, Copy)]
pub struct Guest<'a> {
    pub method: bool,
    pub path: bool,
    pub query: bool,
    pub nonce: Option<&'a [u8]>,
}

/// Let a request in if the agent of this directory signed it for this host in the last five minutes.
#[total]
pub fn admit<'a>(
    directory: &Directory<'_>, label: &[u8], request: &Request<'a>, now: u64,
) -> Result<Guest<'a>, Refusal>
    ensures agent {
        (guest : types.Guest) → result ≡ Ok guest
            → (host_at label.now request.now.agent.now ≡ directory.now.host.now)
                × (path_at label.now request.now.agent.now ≡ directory.now.path.now)
    }
    ensures signed {
        (guest : types.Guest) → result ≡ Ok guest
            → (keyid key : List ℕ) × (parts : List Part) × KeyFor directory.now.keys.now keyid key
                × (right_signature key (base_of label.now request.now.input.now parts)
                    (signature_of label.now request.now.signature.now) ≡ true)
                × (value_of (bytes "\\"@authority\\"") parts ≡ request.now.authority.now)
                × (value_of (bytes "\\"@method\\"") parts ≡ request.now.method.now)
                × (value_of (bytes "\\"@path\\"") parts ≡ request.now.path.now)
                × (value_of (bytes "\\"@query\\"") parts ≡ request.now.query.now)
    }
    ensures covers {
        (guest : types.Guest) (items : List (List ℕ)) → result ≡ Ok guest
            → items ≡ covered label.now request.now.input.now
            → (among (bytes "\\"@authority\\"") items ≡ true)
                × (among (name_of label.now request.now.agent.now) items ≡ true)
                × (guest.method ≡ among (bytes "\\"@method\\"") items)
                × (guest.path ≡ among (bytes "\\"@path\\"") items)
                × (guest.query ≡ among (bytes "\\"@query\\"") items)
    }
    ensures recent {
        (guest : types.Guest) → result ≡ Ok guest
            → (said : Parameters) × Says (value_at label.now request.now.input.now) said
                × InTime said now 300 5 × Unexpired said.expires now 5
    }
{
    let forms = Forms { single: true, origin: true, direct: true };
    let said = claim(&forms, label, request.agent, request.input)?;
    let components = [
        Component { identifier: b"\\"@authority\\"", value: request.authority, required: true },
        Component { identifier: b"\\"@method\\"", value: request.method, required: false },
        Component { identifier: b"\\"@path\\"", value: request.path, required: false },
        Component { identifier: b"\\"@query\\"", value: request.query, required: false },
        said.agent,
    ];
    let mut work = [0u8; 4096];
    let mut covered = [false; 5];
    let visitor = check(
        directory, &forms, label, request.agent, request.input, request.signature, &components, now, 300, 5, &mut work,
        &mut covered,
    )?;
    Ok(Guest { method: covered[1], path: covered[2], query: covered[3], nonce: visitor.parameters.nonce })
}

/// A refusal in words.
fn reason(why: Refusal) -> &'static str {
    match why {
        Refusal::Tag => "the tag is not web-bot-auth",
        Refusal::Expires => "it has no expires",
        Refusal::Keyid => "it has no keyid",
        Refusal::Member => "Signature-Agent is missing, or has nothing for this label",
        Refusal::Address => "the address in Signature-Agent is not a plain https address",
        Refusal::AgentUncovered => "Signature-Agent is not signed",
        Refusal::HostUncovered => "the host is not signed",
        Refusal::Elsewhere => "it names another directory",
        Refusal::Malformed => "the directory is not a key set",
        Refusal::NoKey => "the directory does not have this key",
        Refusal::Signature(Flaw::TooOld) => "it is too old",
        Refusal::Signature(Flaw::TooNew) => "it is from the future",
        Refusal::Signature(Flaw::Expired) => "it has expired",
        Refusal::Signature(Flaw::Unknown) => "it covers a part that we have no value for",
        Refusal::Signature(Flaw::Uncovered) => "the host is not signed",
        Refusal::Signature(Flaw::Signature) => "the signature is wrong",
        _ => "the headers are not in the right form",
    }
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next_bytes() else { return 2; };
    let Some(host) = arguments.next_bytes() else { return 2; };
    let Some(place) = arguments.next_bytes() else { return 2; };
    let Some(keys) = arguments.next() else { return 2; };
    let Some(method) = arguments.next_bytes() else { return 2; };
    let Some(authority) = arguments.next_bytes() else { return 2; };
    let Some(path) = arguments.next_bytes() else { return 2; };
    let Some(query) = arguments.next_bytes() else { return 2; };
    let Some(agent) = arguments.next_bytes() else { return 2; };
    let Some(input) = arguments.next_bytes() else { return 2; };
    let Some(signature) = arguments.next_bytes() else { return 2; };
    let Some(now) = arguments.next() else { return 2; };
    let Ok(now) = now.parse::<u64>() else { return 2; };
    let Ok(keys) = std::fs::read(keys) else { return 2; };
    let directory = Directory { host, path: place, keys: keys.as_slice() };
    let request = Request { method, authority, path, query, agent, input, signature };
    // A request can have more than one signature. Look at four at most.
    for i in 0..4 {
        let Some(label) = label_at(input, i) else {
            if i == 0 {
                println!("refused: no signature");
            }
            return 1;
        };
        match admit(&directory, label, &request, now) {
            Ok(guest) => {
                let Ok(host) = std::str::from_utf8(host) else { return 2; };
                println!("let in: {}", host);
                println!("signed too: method {}, path {}, query {}", guest.method, guest.path, guest.query);
                return 0;
            }
            Err(why) => println!("refused: {}", reason(why)),
        }
    }
    1
}""")}
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "bot_check",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//botauth:stack_botauth",
        "@rattlestack_core//ed25519:stack_ed25519",
        "@rattlestack_core//httpsig:stack_httpsig",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}
<p>In <code>admit</code>, <code>claim</code> reads what the request says, and <code>check</code> checks it with the keys that you fetched. The contract says what is true if a request is let in:</p>
<ul>
  <li><strong><code>agent</code>:</strong> the request names the host and the path of your directory.</li>
  <li><strong><code>signed</code>:</strong> a key of that directory signed this request, with the host, method, path and query that you passed in, as far as the signature covers them.</li>
  <li><strong><code>covers</code>:</strong> the signature covers the host and <code>Signature-Agent</code>. <code>method</code>, <code>path</code> and <code>query</code> say whether it covers these too.</li>
  <li><strong><code>recent</code>:</strong> it was made in the last five minutes and has not expired, with 5 seconds for clocks that differ.</li>
</ul>
<p>The contract does not say when a request has to be let in. A program that refuses everybody would fulfil it too, so the tests below are needed. The contract of <code>check</code> in the library does say it.</p>

<h2>Try it</h2>
<p>The example from the top of the page needs no other tool. The draft publishes its key:</p>
{code("""echo '{"keys": [{"kty": "OKP", "crv": "Ed25519", "x": "JrQLj5P_89iXES9-vFgrIy29clF9CC_oPPsw3c5D0bs"}]}' > draft.json
./bot_check signature-agent.test /.well-known/http-message-signatures-directory draft.json GET example.com / '?' \\
    '"https://signature-agent.test"' \\
    'sig2=("@authority" "signature-agent");created=1735689600;keyid="poqkLGiymh_W0uP6PZFw-dvez3QJT5SolqXBCW38r0U";alg="ed25519";expires=1735693200;nonce="e8N7S2MFd/qrd6T2R3tdfAuuANngKI7LFtKYI/vowzk4lAZYadIX6wW25MwG7DCT9RUKAJ0qVkU0mEeLElW1qg==";tag="web-bot-auth"' \\
    'sig2=:jdq0SqOwHdyHr9+r5jw3iYZH6aNGKijYp/EstF4RQTQdi5N5YYKrD+mCT1HA1nZDsi6nJKuHxUi/5Syp3rLWBA==:' \\
    1735689610""")}
<p>It prints:</p>
{code("""let in: signature-agent.test
signed too: method false, path false, query false""")}
<p>That signature covers only the host and the agent. The draft asks for no more. <strong>So whoever copies it can use it for every page of your site until it is too old.</strong> If <code>path</code> is false, do not let the request do more than read a public page. If <code>query</code> is false and the request has one, anybody may have added it. To refuse such requests, set <code>required</code> to <code>true</code> for the method, the path and the query. Then you also refuse bots that follow the draft.</p>
<p>For your own requests, this Python script plays the bot. It signs with the <a href="https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/">cryptography</a> package and not with our library. Save it as <code>sign.py</code>:</p>
{code("""# sign.py SECRET LABEL AGENT PARTS [CLAIMED]: write SECRET.json, and print the three headers of a signed request.
import base64, hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def url64(data):
    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def key(name):
    # Test keys that everybody can compute. Make a real one with Ed25519PrivateKey.generate().
    secret = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(name.encode()).digest())
    x = url64(secret.public_key().public_bytes_raw())
    jwk = {"crv": "Ed25519", "kty": "OKP", "x": x}
    return secret, jwk, url64(hashlib.sha256(json.dumps(jwk, separators=(",", ":")).encode()).digest())

name, label, agent, parts = sys.argv[1:5]
secret, jwk, keyid = key(name)
Path(name + ".json").write_text(json.dumps({"keys": [jwk]}))
if len(sys.argv) > 5:
    keyid = key(sys.argv[5])[2]  # claim the key of somebody else

request = {"@authority": "example.com", "@method": "GET", "@path": "/items", "@query": "?page=2"}
lines = [(f'"{part}"', request[part]) for part in parts.split()]
if agent.startswith('"'):
    lines.append(('"signature-agent"', agent))
else:
    lines.append((f'"signature-agent";key="{label}"', agent.split("=", 1)[1]))

value = "(" + " ".join(part for part, _ in lines) + ")"
value += f';created=1800000000;expires=1800000300;nonce="abc123";keyid="{keyid}";tag="web-bot-auth"'
base = "".join(f"{part}: {text}\\n" for part, text in lines) + '"@signature-params": ' + value
print(agent)
print(f"{label}={value}")
print(f"{label}=:{base64.b64encode(secret.sign(base.encode())).decode()}:")""")}
<p>Now a bot signs a request for <code>/items</code>. We check it as it is, then for another path, and then 306 seconds after it was made:</p>
{code("""WELL=/.well-known/http-message-signatures-directory
ask() {  # HOST PLACE KEYS PATH NOW: check the request in the file headers
    ./bot_check "$1" "$2" "$3" GET example.com "$4" '?page=2' \\
        "$(sed -n 1p headers)" "$(sed -n 2p headers)" "$(sed -n 3p headers)" "$5"
}
python3 sign.py bot sig1 '"https://bot.example"' '@authority @method @path' > headers
cat headers
ask bot.example $WELL bot.json /items 1800000010
ask bot.example $WELL bot.json /export 1800000010
ask bot.example $WELL bot.json /items 1800000306""")}
<p>It prints:</p>
{code(""""https://bot.example"
sig1=("@authority" "@method" "@path" "signature-agent");created=1800000000;expires=1800000300;nonce="abc123";keyid="nLfw0ER_1ZGXb6nYkt_4-r3g7Xrs1tPh3f6WEkuflvQ";tag="web-bot-auth"
sig1=:iirirv8xrtKdaxcKSz8AqC5aTrwj+4lKap6ADSG0gXryuiI7gEbqL+18vHycJreM5jFt4IYaX9MPJAVOkG3PBw==:
let in: bot.example
signed too: method true, path true, query false
refused: the signature is wrong
refused: it is too old""")}

<h2>A bot that claims the address of another</h2>
<p>A thief signs with a key of its own. First it writes the address of the bot into <code>Signature-Agent</code>. Then it also writes the <code>keyid</code> of the bot. At last it uses its own address:</p>
{code("""python3 sign.py thief sig1 '"https://bot.example"' '@authority @method @path' > headers
ask bot.example $WELL bot.json /items 1800000010
python3 sign.py thief sig1 '"https://bot.example"' '@authority @method @path' bot > headers
ask bot.example $WELL bot.json /items 1800000010
python3 sign.py thief sig1 '"https://thief.example"' '@authority @method @path' > headers
ask bot.example $WELL bot.json /items 1800000010""")}
<p>It prints:</p>
{code("""refused: the directory does not have this key
refused: the signature is wrong
refused: it names another directory""")}
<p>The third one may be an honest bot that you do not know. It needs its own directory, and then it is let in under its own name.</p>
<p>The program exits with 0 if the request is let in, with 1 if not, and with 2 if an argument is missing or wrong. We also ran it with the draft's other Ed25519 example, and with the second and the third form of the header. All were let in.</p>

<h2>What your server has to do itself</h2>
<h3>1. Fetch the keys safely</h3>
<p><strong>Say truthfully where the keys came from.</strong> The library believes you. We gave the program the thief's keys and said that they came from <code>bot.example</code>:</p>
{code("""python3 sign.py thief sig1 '"https://bot.example"' '@authority @method @path' > headers
ask bot.example $WELL thief.json /items 1800000010""")}
<p>It let the thief in as the bot:</p>
{code("""let in: bot.example
signed too: method true, path true, query false""")}
<p><strong>A stranger chose the address in <code>Signature-Agent</code>.</strong> If your server fetches whatever stands there, a stranger can make it call machines inside your own network, or send many requests to somebody else. The easiest way out is a short list of bots that you know. Fetch their keys on a timer, keep a copy, and fetch nothing because of a request.</p>
<p>If you want to let in bots that you do not know yet, then do all of this:</p>
<ul>
  <li>Use only <code>https</code>, and check the certificate.</li>
  <li>Refuse addresses inside your network. Look at the IP address that you really connect to, because a harmless name can point to <code>127.0.0.1</code>. The library does not look at this.</li>
  <li>Do not follow redirects, and take only an answer with status 200. The draft demands both.</li>
  <li>Limit the time, the size after unpacking, the number of keys, and how many fetches a sender can cause.</li>
  <li>Keep the answer for a while, such as a day at most, and then fetch it again. A bot that lost a key takes it out of its directory, and you notice only then. Keep a failure for a few minutes.</li>
  <li>Take only the media type <code>application/http-message-signatures-directory+json</code>, which the draft demands.</li>
  <li>Keep the keys of each bot apart. In one table of all keys, each bot could pass as the others.</li>
  <li>Send no cookies or passwords with the fetch.</li>
</ul>
<p>Take <code>host</code> and <code>path</code> for the fetch from <code>claim</code>, and not from a parser of your own. Until <code>check</code> says yes, they are only what somebody wrote. Do not block a bot because of a bad request in its name.</p>
<h3>2. Remember nonces</h3>
<p>A nonce is a text that the sender uses only once. The library reads it but remembers nothing. Someone who copies a signed request can send it again for about five minutes, and it is let in each time. If that can do harm, refuse a request where <code>nonce</code> is <code>None</code>, and one whose nonce you have seen from the same agent. With the times in this program, keep each for 311 seconds. Store and compare it in one step, or two copies that arrive together both pass. The draft does not demand a nonce, so some bots may send none.</p>
<h3>And pass in the right values</h3>
<p><strong>For <code>authority</code>, give the name of your own site, and not what the <code>Host</code> header says.</strong> Every site that a bot visits gets a signature for that site. If your server takes the host from the request, another site can send the bot's headers on to you with its own name in <code>Host</code>, and it is let in as the bot. If you have several names, look the header up in your list first. Write the name in small letters and without the port 443.</p>
<p>Take the path and the query as they came, before anything is decoded. If a header comes more than once, join its values with a comma and a space. Limit the length of the headers.</p>

<h2>What about the body?</h2>
<p>The signature does not cover the body itself, but it can cover the header <code>Content-Digest</code>, which has a hash of the body. Require that header in the list of components and compare it with the body, as <a href="{CORE}/tree/v0.20.0/examples/signed_request">this example</a> does with the library <a href="{CORE}/tree/v0.20.0/digest">digest</a>.</p>

<h2>What "proved" means here</h2>
<p>The prover checks the contract of <code>admit</code> for every input, and not only for the ones that we tried. We made two mistakes on purpose to see it refuse them:</p>
<ul>
  <li>We took the place of the directory from the request. Then the thief, with its own address and its own keys, was let in as <code>bot.example</code>. The prover refused this program at the clause <code>agent</code>.</li>
  <li>We always said that the path is signed. Then a request for <code>/export</code> was reported with a signed path that nobody had signed. The prover refused this one at <code>covers</code>.</li>
</ul>
<p>For the program on this page we ran the quick check of the proofs, which Rattle calls a trial, and it passed. We have not run a full build of it with its proofs. The runs above are from a copy that was compiled without proofs.</p>
<p>These things are not proved:</p>
<ul>
  <li><strong>That the keys are the right ones.</strong> No proof can see where you got them.</li>
  <li><strong>That nobody can sign without the key.</strong> This is an assumption about Ed25519.</li>
  <li><strong>That our <a href="{CORE}/blob/v0.20.0/botauth/specs/Defs.antt">written definition</a> fits the draft.</strong> You can read it next to the draft. <strong>The draft is not a standard, and drafts change.</strong> We used <a href="https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-01">version 01</a>, from 29 October 2026. Look for <a href="https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/">the newest one</a>.</li>
  <li><strong>Timing.</strong> The proofs cover the output only.</li>
  <li><strong>That the bot means well.</strong> You learn who sent the request. Anybody can make a key and a directory.</li>
</ul>
<p>The library is stricter than the draft in some points. It takes only Ed25519 keys, for example, and no address with a query. <a href="{CORE}/tree/v0.20.0/botauth">Its page</a> lists them all.</p>
<p>No independent review. Rattle is a research toolchain, and nobody has audited the library. <strong>Do not protect real secrets with it.</strong></p>

<h2>How do I check a signature without Rattle?</h2>
<ul>
  <li><strong>Your CDN may do it already.</strong> <a href="https://developers.openai.com/commerce/agent-access">OpenAI's page</a> says that Akamai, Cloudflare, HUMAN and Vercel verify the signatures of ChatGPT without more work from you.</li>
  <li><strong>A library for TypeScript and Rust:</strong> <a href="https://github.com/cloudflare/web-bot-auth">web-bot-auth</a> from Cloudflare. <a href="https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth">Google's page</a> links to it for example programs. Its last changes were from 20 December 2026 when we looked. It says that it has not been audited either. We have not run it. The two jobs for your server stay the same.</li>
</ul>
<p>A request without a signature is not always a fake. Google says that not every request is signed, and that you should go on checking IP addresses, reverse DNS and user agents as well.</p>""",
    ),
    dict(
        slug="send-a-web-push-message-with-proved-code",
        question="How do I encrypt a Web Push message and make its VAPID header?",
        summary="What a server needs to send a browser notification: the encrypted body, the signed token, the headers, and a small proved program.",
        answer=("A push message needs two things from your server: a body that is encrypted with the browser's public key (RFC 8291), and an "
                "<code>Authorization: vapid</code> header with a token that you signed (RFC 8292). Send both with a <code>TTL</code> header in a POST request to the address that the browser gave you. "
                "The program below makes them with <code>webpush</code> from RattleStack Core. It is proved that the browser gets exactly your text. Your server brings fresh random bytes for each message and sends the request."),
        body=f"""<h2>What the browser gives you</h2>
<p>A page subscribes with your public key as the <code>applicationServerKey</code>. Then it sends three values to your server:</p>
<ul>
  <li><strong><code>endpoint</code></strong>, an address at the browser's push service. You will send your messages there.</li>
  <li><strong><code>p256dh</code></strong>, the browser's public key for this subscription: 65 bytes, in base64url.</li>
  <li><strong><code>auth</code></strong>, 16 secret bytes, in base64url.</li>
</ul>
<p>Keep them secret. Whoever has <code>p256dh</code> and <code>auth</code> can make messages that this browser opens.</p>

<h2>What you send</h2>
{code("""POST /p/abc HTTP/1.1
Host: push.example.net
Authorization: vapid t=TOKEN, k=YOUR-PUBLIC-KEY
Content-Encoding: aes128gcm
TTL: 86400

THE ENCRYPTED BODY""")}
<ul>
  <li><strong>The body</strong> is encrypted for the browser. The push service sees its length and not its text.</li>
  <li><strong>The token</strong> says which server sends, and how to reach you. It names the push service as its audience and ends after at most 24 hours. You can use it again for all browsers at the same push service.</li>
  <li><strong><code>TTL</code></strong> says for how many seconds the push service should keep the message. Without it the answer is an error 400, by <a href="https://www.rfc-editor.org/rfc/rfc8030#section-5.2">RFC 8030</a>.</li>
</ul>
<p>The answer 201 means that the push service took the message. 404 means that the subscription is gone, so delete it.</p>

<h2>The program</h2>
<p>First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <code>webpush</code> is in Core from version 0.21.0. This function makes both values for a text of at most 512 bytes:</p>
{code("""use stack_p256sign::public_key;
use stack_webpush::{Fresh, Subscription, check, open, origin, seal, vapid};

ghost { from Rattle.stack_p256sign.specs.Defs use public_key as public_key_of };
ghost { from Rattle.stack_webpush.specs.Defs use authorization, claims_of, opened, origin_of, point };
ghost { from native.List use take };

/// What a browser gave to the site, and the site stored.
#[derive(Clone, Copy)]
struct Browser<'a> {
    endpoint: &'a [u8],
    public_key: &'a [u8; 65],
    auth_secret: &'a [u8; 16],
}

/// The field `Authorization` and the body of a request to the push service, for a text of at most 512 bytes. The results
/// are their lengths. The token is good for twelve hours from `now`.
fn message(
    secret: &[u8; 32], contact: &[u8], browser: &Browser<'_>, fresh: Fresh, text: &[u8], now: u64, field: &mut [u8],
    body: &mut [u8],
) -> Option<(usize, usize)>
    ensures readable {
        (n m : ℕ) → result ≡ Some (n, m)
            → (ua_private ua : List ℕ) → public_key_of ua_private ≡ Some ua → browser.now.public_key.now ≡ point ua
            → opened ua_private browser.now.auth_secret.now (take m body.new) ≡ Some text.now
    }
    ensures even { (n m : ℕ) → result ≡ Some (n, m) → m ≡ 615 }
    ensures signed {
        (n m : ℕ) → result ≡ Some (n, m)
            → (expires : ℕ) × (now < expires) × (expires ≤ now + 86400)
                × (authorization secret.now (claims_of (origin_of browser.now.endpoint.now) expires contact.now)
                    ≡ Some (take n field.new))
    }
{
    if text.len() > 512 {
        return None;
    }
    let expires = now.saturating_add(43200);
    let Ok(n) = vapid(secret, browser.endpoint, contact, now, expires, field) else { return None; };
    let to = Subscription { public_key: browser.public_key, auth_secret: browser.auth_secret };
    let Ok(m) = seal(&to, fresh, text, 512 - text.len(), body) else { return None; };
    Some((n, m))
}""")}
<p><a href="{CORE}/tree/v0.21.0/examples/push_message">The whole example</a> also plays the push service and the browser, and checks that another key, another address and an old token are refused.</p>

<h2>What the proof says</h2>
<ul>
  <li><strong><code>readable</code>:</strong> the browser whose key and <code>auth</code> you used gets exactly this text.</li>
  <li><strong><code>even</code>:</strong> every body has 615 bytes, so the length says nothing about the text.</li>
  <li><strong><code>signed</code>:</strong> the header is the one that RFC 8292 describes, for the push service of this address, and the token ends within 24 hours.</li>
</ul>
<p>In the library itself it is also proved that a push service which follows the definition accepts the token until it ends.</p>

<h2>What is left to you</h2>
<ul>
  <li><strong>Random bytes.</strong> Take 32 bytes for the secret and 16 for the salt from your operating system, new for every message. If you use them twice, someone who sees both bodies learns how the texts differ.</li>
  <li><strong>The address comes from a stranger.</strong> Anybody can send your server a subscription with any <code>endpoint</code>. Compare its host with a list of the push services that you know, or your server can be made to send requests into your own network. <code>https://127.1/</code> is such an address too.</li>
  <li><strong>Seconds.</strong> The time is in seconds since 1970. In JavaScript, <code>Date.now()</code> gives milliseconds.</li>
  <li><strong>A contact.</strong> Give a <code>mailto:</code> or <code>https:</code> address. The RFC lets you leave it out, but <a href="https://mozilla-services.github.io/autopush-rs/http.html">Mozilla's push service</a> says that there must be one.</li>
  <li><strong>One key for tokens, and nothing else.</strong> Keep it. With a new one, browsers have to subscribe again.</li>
  <li><strong>Short texts.</strong> A body has at most 4096 bytes. That is 3993 bytes for the text and the padding.</li>
</ul>

<h2>What is not proved</h2>
<ul>
  <li><strong>That the encryption is hard to break.</strong> That is an assumption about P-256, HKDF and AES-GCM.</li>
  <li><strong>Timing.</strong> The proofs cover the output only.</li>
  <li><strong>That real push services take it.</strong> We checked the library against the examples of the three standards and against OpenSSL, and sent nothing to a real service.</li>
</ul>
<p>No independent review. Rattle is a research toolchain, and nobody has audited the library. <strong>Do not protect real secrets with it.</strong></p>

<h2>How do I send one without Rattle?</h2>
<p>Use <a href="https://github.com/web-push-libs/web-push">web-push</a> for Node.js or <a href="https://github.com/web-push-libs/pywebpush">pywebpush</a> for Python. Both were still being changed in December 2026.</p>""",
    ),
    dict(
        slug="fetch-a-user-url-without-ssrf",
        question="How do I fetch a URL from a user without SSRF?",
        summary="How to prevent server-side request forgery when your server fetches a URL from a user: what to check, in which order, with programs to copy.",
        answer=("To prevent SSRF when your server fetches a URL that a user gave, do not judge the text. Take the URL apart once, allow only <code>http</code> and <code>https</code> and their ports, "
                "look the name up once, and check every IP address that comes back. Then connect to an address that you checked, and not to the name. "
                "Keep the name for the <code>Host</code> header and the certificate. Use no proxy, and do all of it again for each redirect, or follow none. "
                "Below are a program in Python, the same step for Node.js, and two proved libraries for Rattle."),
        body=f"""<h2>What is SSRF?</h2>
<p>SSRF means server-side request forgery, <a href="https://cwe.mitre.org/data/definitions/918.html">CWE-918</a>. Webhooks, link previews and "import from URL" all make your server send a request to a place that a stranger chose. Your server can reach machines that the stranger cannot: itself, your database, and the metadata service of your cloud.</p>
<p>If you know all the servers that you need, keep a list of them and compare the whole host name with it. That is the easiest way out. Do not compare only the start or the end: <code>https://good.example.evil.example/</code> starts with <code>https://good.example</code>, and <code>evilgood.example</code> ends with <code>good.example</code>. The rest of this page is for when you cannot make such a list.</p>

<h2>Why does a list of bad names or a pattern fail?</h2>
<p>This looks like a check:</p>
{code("""BLOCKED = ("localhost", "127.", "10.", "192.168.", "169.254.")

def looks_safe(host):
    return not host.startswith(BLOCKED)

for host in ("127.0.0.1", "2130706433", "0x7f.1", "[::1]", "[::ffff:169.254.169.254]", "intranet"):
    print(host, looks_safe(host))""")}
<p>It stops the first one and says <code>True</code> to the other five. A longer list does not help, because anybody can let a name of their own point to <code>127.0.0.1</code>. Nothing in that name looks wrong.</p>

<h2>Two programs can see two hosts in one text</h2>
<p>If one program checks the text and another one fetches it, they may not mean the same server. Try it. It connects to nothing:</p>
{code(r'''python3 -c 'from urllib.parse import urlsplit; print(urlsplit(r"http://good.example\@evil.example/").hostname)'
node -p 'new URL(String.raw`http://good.example\@evil.example/`).hostname' ''')}
<p>Python 3.15 prints <code>evil.example</code>, and Node.js 24 prints <code>good.example</code>. Neither has a bug here. They follow two standards. The <a href="https://url.spec.whatwg.org/">URL Standard</a> of the WHATWG reads the backslash as a slash, so the host ends there. <a href="https://www.rfc-editor.org/rfc/rfc3986">RFC 3986</a> does not allow a backslash at all, but its rule for splitting a text takes everything before the <code>@</code> for a user name.</p>
<p>IP addresses have several spellings too:</p>
<ul>
  <li><strong><code>2130706433</code></strong> is <code>127.0.0.1</code> as one number. Python's <code>ipaddress</code> says that it is no address. But <code>urlopen("http://2130706433/")</code> in the same Python connects to <code>127.0.0.1</code>.</li>
  <li><strong><code>0177.0.0.1</code></strong> is <code>127.0.0.1</code> if a zero in front means octal. The URL Standard says so, and so does the system function <code>getaddrinfo</code> on Ubuntu 24.04. On our Mac the same function gives <code>177.0.0.1</code>, a public address that belongs to somebody else.</li>
  <li><strong><code>::ffff:169.254.169.254</code></strong> is an IPv4 address <a href="https://www.rfc-editor.org/rfc/rfc4291#section-2.5.5.2">inside an IPv6 address</a>. It is in no IPv4 network by its form. In Python, <code>ip_address("::ffff:169.254.169.254") in ip_network("169.254.0.0/16")</code> is <code>False</code>. Take the IPv4 address out first, with <code>ipv4_mapped</code>.</li>
</ul>
<p>RFC 3986 warns about such spellings in <a href="https://www.rfc-editor.org/rfc/rfc3986#section-7.4">section 7.4</a>. The way out is to take the text apart once, and to hand on the parts and the address, never the text.</p>

<h2>The name can lead somewhere else the second time</h2>
<p>Say you look a name up, see a public address, and give the URL to your HTTP client. The client looks the name up again. Whoever owns the name can answer with a public address first and with <code>127.0.0.1</code> a moment later. A DNS answer may have a lifetime of zero, which means by <a href="https://www.rfc-editor.org/rfc/rfc1035#section-3.2.1">RFC 1035</a> that nobody should keep it. This is called DNS rebinding.</p>
<p>We played it through on one computer with a resolver that gives two answers. The check saw <code>8.8.8.8</code> and passed, and then <code>urlopen</code> read a page from <code>127.0.0.1</code>.</p>
<p>So look the name up once, check the addresses, and connect to one of these addresses.</p>
<p>Websites use the same trick to reach a server on your own computer. <a href="../protect-a-localhost-mcp-server/">Another guide</a> shows how to stop that. An MCP client fetches URLs of strangers when it looks for a login server, and <a href="../find-the-authorization-server-of-an-mcp-server/">this guide</a> is about the other checks there.</p>

<h2>Redirects start everything again</h2>
<p>A good server can answer with <code>302</code> and <code>Location: http://127.0.0.1/admin</code>. Python's <code>urlopen</code> follows that, and so does <code>fetch</code> in Node.js, because <code>follow</code> is the default in the <a href="https://fetch.spec.whatwg.org/#concept-request-redirect-mode">Fetch Standard</a>. We tried both against a server on <code>127.0.0.1</code>.</p>
<p>The easiest answer is to follow none. In <code>fetch</code>, write <code>redirect: "error"</code>. If you need redirects, join the new address with the old one, because it may be relative. Then start from the top, with every check, and stop after a few.</p>

<h2>A proxy undoes your check</h2>
<p>With a proxy, your server does not connect to the address that you checked. The proxy gets the URL, looks the name up itself, and connects to what it finds.</p>
<p>This can happen without a word in your code. Python's <code>urllib</code> <a href="https://docs.python.org/3/library/urllib.request.html#urllib.request.getproxies">takes a proxy</a> from variables such as <code>http_proxy</code>. Node.js 24 does it <a href="https://nodejs.org/docs/latest-v24.x/api/cli.html#--use-env-proxy">if you turn it on</a> with <code>NODE_USE_ENV_PROXY=1</code>. Turn proxies off for these requests. If your network lets you out only through a proxy, then the proxy has to check the addresses.</p>

<h2>Which addresses lead inside?</h2>
<p>IANA keeps the lists of special addresses, for <a href="https://www.iana.org/assignments/iana-ipv4-special-registry/">IPv4</a> and for <a href="https://www.iana.org/assignments/iana-ipv6-special-registry/">IPv6</a>. Each row says whether the block is globally reachable. Allow only what is. That also keeps out the metadata services of these clouds, by the addresses in their own documents:</p>
<ul>
  <li><strong><code>169.254.169.254</code></strong> at <a href="https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html">AWS</a>, <a href="https://docs.cloud.google.com/compute/docs/metadata/querying-metadata">Google Cloud</a>, <a href="https://learn.microsoft.com/en-us/azure/virtual-machines/instance-metadata-service">Azure</a> and <a href="https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/gettingmetadata.htm">Oracle Cloud</a>.</li>
  <li><strong>With IPv6:</strong> <code>fd00:ec2::254</code> at AWS, <code>fd20:ce::254</code> at Google Cloud and <code>fd00:c1::a9fe:a9fe</code> at Oracle Cloud.</li>
  <li><strong><code>100.100.100.200</code></strong> at <a href="https://www.alibabacloud.com/help/en/ecs/user-guide/view-instance-metadata">Alibaba Cloud</a>.</li>
  <li><strong><code>169.254.170.23</code></strong> for the <a href="https://docs.aws.amazon.com/eks/latest/userguide/pod-id-how-it-works.html">credentials of a pod</a> in Amazon EKS.</li>
</ul>
<p>At AWS, such a page can hold <a href="https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-metadata-security-credentials.html">temporary keys</a> of your server's role. <a href="https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html">Set AWS to accept only IMDSv2</a>, which needs a token from a <code>PUT</code> request first. Google Cloud and Azure refuse a request without a special header. That helps if a check fails. It does not protect your other servers.</p>
<p><strong>Some public addresses lead inside too</strong>, and no registry tells you:</p>
<ul>
  <li><a href="https://learn.microsoft.com/en-us/azure/virtual-network/what-is-ip-address-168-63-129-16"><code>168.63.129.16</code></a> leads to services of the Azure platform.</li>
  <li><a href="https://docs.cloud.google.com/vpc/docs/configure-private-google-access"><code>199.36.153.4/30</code> and <code>199.36.153.8/30</code></a> lead to Google's own services from inside Google Cloud.</li>
  <li>Your own servers may have public addresses, above all with IPv6.</li>
</ul>
<p>Block the ones that matter to you. This list is not complete.</p>

<h2>Connect to the address, keep the name</h2>
<p>The server on the other side still has to know which site you want, so send the name in the <code>Host</code> header. For <code>https</code>, give the name to TLS as well, and check the certificate against the name. <a href="https://www.rfc-editor.org/rfc/rfc9110#section-4.3.4">RFC 9110</a> demands this check. Never turn it off to make a connection to an address work.</p>
<p>Allow only the ports that you need. Otherwise your server can be used to knock on any port of any machine, such as 25 for mail.</p>

<h2>A program in Python</h2>
<p>This needs only Python's own library. Save it as <code>fetch.py</code>:</p>
{code(r'''"""fetch.py URL: get a URL from a stranger, or say why not."""
import http.client
import ipaddress
import socket
import ssl
import sys
from urllib.parse import urlsplit

PORTS = {"http": 80, "https": 443}
LIMIT = 1_000_000
# A public address that leads inside, and networks that some versions of Python call global. Add your own: see below.
BLOCKED = [ipaddress.ip_network(n) for n in (
    "168.63.129.16/32", "192.88.99.0/24", "192.0.0.0/24", "2002::/16", "3fff::/20")]


def may_connect(text):
    address = ipaddress.ip_address(text)
    if address.version == 6:
        if address.ipv4_mapped:
            address = address.ipv4_mapped
        elif address not in ipaddress.ip_network("2000::/3"):
            return False
    return address.is_global and not address.is_multicast and not any(address in n for n in BLOCKED)


def fetch(url):
    parts = urlsplit(url)
    if parts.scheme not in PORTS or not parts.hostname or "@" in parts.netloc or not url.isascii():
        raise ValueError("not a plain http or https URL")
    name, port = parts.hostname, PORTS[parts.scheme]
    if parts.port not in (None, port):
        raise ValueError("this port is not allowed")

    # Look the name up once, and keep the addresses.
    found = [entry[4][0] for entry in socket.getaddrinfo(name, port, type=socket.SOCK_STREAM)]
    if not found or not all(may_connect(address) for address in found):
        raise ValueError("the name leads to an address that is not allowed")

    # Connect to the address. The name is only for the Host header and the certificate.
    sock = socket.create_connection((found[0], port), timeout=5)
    try:
        if parts.scheme == "https":
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=name)
            connection = http.client.HTTPSConnection(name, port)
        else:
            connection = http.client.HTTPConnection(name, port)
        connection.auto_open = 0
        connection.sock = sock
        connection.request("GET", (parts.path or "/") + ("?" + parts.query if parts.query else ""))
        answer = connection.getresponse()
        if answer.status != 200:
            raise ValueError(f"status {answer.status}")
        body = answer.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise ValueError("the answer is too long")
        return body
    finally:
        sock.close()


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write(fetch(sys.argv[1]))
    except (ValueError, OSError, http.client.HTTPException) as why:
        sys.exit(f"refused: {why}")''')}
<p>We ran it with Python 3.9.6, 3.12.3 and 3.15.3. It refused these, and made no connection:</p>
{code(r"""http://127.0.0.1/            http://2130706433/         http://127.1/
http://[::1]/                http://169.254.169.254/    http://[::ffff:169.254.169.254]/
http://[fd00:ec2::254]/      http://[fd20:ce::254]/     http://100.100.100.200/
http://168.63.129.16/        http://8.8.8.8:25/         http://good.example\@127.0.0.1/""")}
<p><code>http://0177.0.0.1/</code> shows why the order matters. Ubuntu reads it as <code>127.0.0.1</code>, and the program refuses it. Our Mac reads it as <code>177.0.0.1</code>, a public address, and the program would connect to just that one. In both cases it is the address that was checked.</p>
<p>With servers of our own on <code>127.0.0.1</code>, and the address rule turned off for this test, we also saw that it looks a name up once, ignores <code>http_proxy</code>, does not follow a redirect, stops at a million bytes, and refuses a certificate for another name.</p>
<p>What it does not do:</p>
<ul>
  <li><strong>Limit the whole time.</strong> The five seconds are for each step. A server that sent one byte per second kept it busy for eight. The lookup of the name has no limit at all. Run it where you can stop it from outside.</li>
  <li><strong>Try a second address</strong> if the first does not answer.</li>
  <li><strong>Know the newest tables.</strong> <code>is_global</code> uses the table of your Python version. <a href="https://docs.python.org/3/library/ipaddress.html#ipaddress.IPv4Address.is_global">Python 3.13 corrected some mistakes</a> in it. The program adds a few rules of its own, such as for multicast and for <code>2002::/16</code>, where an IPv6 address can have an inside IPv4 address in it. We compared it with our model of IANA's tables on 517,494 addresses, with Python 3.9.6, 3.12.3 and 3.15.3. It let in none that the model refuses. It refuses some that are reachable, such as all of <code>64:ff9b::/96</code>.</li>
</ul>

<h2>The same step in Node.js</h2>
<p>Look the name up once with <code>dns.promises.lookup(name, {{ all: true }})</code> and check each address. Check also that <code>url.protocol</code> is <code>https:</code> and that <code>url.port</code> is empty, which means 443. Then connect like this. It is for a URL with a name, and not with an address:</p>
{code("""// The address has passed the check. The name is for the Host header and the certificate.
import { request } from "node:https";

export function get(url, address, done) {
  return request({
    host: address, port: url.port || 443, path: url.pathname + url.search,
    servername: url.hostname, headers: { host: url.host }, agent: false,
  }, done).end();
}""")}
<p>With Node.js 24.20, this reached our test server under its name, and refused it under another name with <code>ERR_TLS_CERT_ALTNAME_INVALID</code>. It does not follow redirects. <code>agent: false</code> also keeps it from the proxy that <code>NODE_USE_ENV_PROXY</code> sets. It has no limits for time and size, so add yours.</p>

<h2>With proved libraries in Rattle</h2>
<p><a href="https://github.com/anthropics/rattle">Rattle</a> is a language whose compiler checks proofs about your code. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. Two libraries for this job are in Core from version 0.24.0:</p>
<ul>
  <li><strong><a href="{CORE}/tree/v0.24.0/weburl">weburl</a></strong> takes an http or https URL apart. It refuses what the two standards read differently, such as a backslash, an <code>@</code>, or <code>0177.0.0.1</code>.</li>
  <li><strong><a href="{CORE}/tree/v0.24.0/ipaddr">ipaddr</a></strong> reads addresses and networks, and says whether an address is globally reachable by the tables of IANA.</li>
</ul>
{code("""use stack_ipaddr::{Address, is_global, unmapped};
use stack_weburl::{Host, WebUrl, read};

ghost { use Rattle.stack_ipaddr.specs.Networks as networks };
ghost { use Rattle.stack_weburl.specs as weburl };
ghost { use Rattle.stack_weburl.types as types_of };

/// The first example of the README: a URL that a user gave, if a server may try to fetch it. If the host is a name, look it up
/// once, give each address to `may_connect`, and connect to one of those. Proved from the contracts.
fn to_fetch(text: &[u8]) -> Option<WebUrl<'_>>
    ensures form { (url : _) → result ≡ Some url → weburl.IsUrl url text.now }
    ensures port { (url : _) → result ≡ Some url → (url.port ≡ 80) ⊎ (url.port ≡ 443) }
    ensures reachable {
        (url : _) (address : _) → result ≡ Some url → url.host ≡ types_of.Address address
            → networks.global (networks.unmapped address) ≡ true
    }
{
    let url = read(text)?;
    if url.port != 80 && url.port != 443 {
        return None;
    }
    match url.host {
        Host::Address(address) => if may_connect(address) { Some(url) } else { None },
        Host::Name(_) => Some(url),
    }
}

fn may_connect(address: Address) -> bool
    ensures value { result ≡ networks.global (networks.unmapped address) }
{
    is_global(unmapped(address))
}""")}
<p>Put <code>#![total]</code> at the top of the file. The same two functions are in <a href="{CORE}/blob/v0.24.0/weburl/tests/src/main.rt">the tests of weburl</a>, with these cases:</p>
<ul>
  <li><strong>Some:</strong> <code>https://good.example/hook?id=7</code>, <code>http://8.8.8.8/</code> and <code>https://[2606:4700:4700::1111]:443/</code>.</li>
  <li><strong>None:</strong> <code>http://[::ffff:169.254.169.254]/</code>, <code>http://2130706433/</code>, <code>http://good.example:25/</code> and <code>http://good.example\\@127.0.0.1/</code>.</li>
</ul>
<p>If the host is a <code>Name</code>, you are not done. Look it up once, give every address to <code>may_connect</code>, and connect to one that passed. Send <code>url.authority</code> as the <code>Host</code> header, and check the certificate against the name. If <code>url.path</code> is empty, ask for <code>/</code>. Never send <code>url.fragment</code>.</p>
<p>To start from a finished project, run:</p>
{code(f'''{INSTALL}
rattle-stack setup fetcher --with weburl''')}
<p>Its <code>url_to_fetch</code> is stricter: only https on port 443. Its <code>address_to_connect</code> also refuses five public networks that lead inside Azure and Google Cloud, and you can add your own. Give it every address that you look up, also one that stands in the URL.</p>

<h2>What the proof says</h2>
<p>For every text, and not only for the ones that we tried:</p>
<ul>
  <li><strong><code>form</code>:</strong> what comes back is a URL by our <a href="{CORE}/blob/v0.24.0/weburl/specs/Defs.antt">written definition</a>, and its parts are the parts of your text.</li>
  <li><strong><code>port</code>:</strong> the port is 80 or 443.</li>
  <li><strong><code>reachable</code>:</strong> if the host is an address, then it is globally reachable by the tables, also if it was an IPv4 address inside an IPv6 one.</li>
</ul>
<p>We took the check of the port out, and the prover refused the program at <code>port</code>. We let every address through, and it refused that at <code>reachable</code>. For the listing above we ran the quick check of the proofs, which Rattle calls a trial, and it passed. We have not run a full build of this listing alone.</p>

<h2>What the proof does not say</h2>
<ul>
  <li><strong>Nothing about DNS or connections.</strong> The libraries look nothing up and connect to nothing. One lookup, the right address, the certificate, redirects, proxies and limits stay with your program.</li>
  <li><strong>That an accepted URL is safe.</strong> <code>http://localhost/</code> comes back as a name. Only the address shows where it leads.</li>
  <li><strong>That both standards agree on what is accepted.</strong> This is tested and not proved. Python's <code>urlsplit</code>, <code>URL</code> in Node.js 24 and the pattern in RFC 3986 found the same parts in all 40,019 accepted texts of our test.</li>
  <li><strong>That the tables fit your network.</strong> They are those of IANA on 2 January 2027, and they do not know <code>168.63.129.16</code> or your own servers. Block those with <code>contains</code> from ipaddr. If you block IPv4 networks, block them in <code>64:ff9b::/96</code> too, because a network with NAT64 can translate such an address back. <a href="{CORE}/tree/v0.24.0/ipaddr">The page of ipaddr</a> shows how.</li>
</ul>
<p>We attacked both libraries before their release, with 289 wrong programs and definitions. The prover refused 254. Of the 35 that it accepted, 22 were wrong definitions with code that agreed, and new lemmas refuse those now. The other 13 were harmless. The reports are <a href="{CORE}/blob/v0.24.0/docs/contract-attacks/round-13.md">here for ipaddr</a> and <a href="{CORE}/blob/v0.24.0/docs/contract-attacks/round-14.md">here for weburl</a>. No independent review. Rattle is a research toolchain, and nobody has audited the libraries.</p>

<h2>One more wall</h2>
<p>A check in your code can have a hole. So let the program that fetches run where it can reach nothing inside: on a machine or in a network of its own, with a firewall that lets it out only to the internet. Give it no keys. Do not show users why a fetch failed, because "refused" and "no answer" tell them what is there.</p>
<p>The <a href="https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html">OWASP cheat sheet on SSRF</a> has more on lists of allowed servers.</p>""",
    ),
    dict(
        slug="protect-a-localhost-mcp-server",
        question="How do I protect an MCP server on localhost from websites?",
        summary="How to stop websites and DNS rebinding from reaching an MCP server, development server or dashboard on your own computer, with programs to copy.",
        answer=("Websites can send requests to a server on your own computer. Before anything else, compare the <code>Host</code> header with a list that you wrote, such as <code>localhost:8080</code>. "
                "If there is an <code>Origin</code> header, compare it with a list too, and never with <code>Host</code>. If there is none, refuse the request when <code>Sec-Fetch-Site</code> names another site. "
                "Answer <code>403</code>. Bind the server to <code>127.0.0.1</code>, and ask for a token, because other programs can write any header. "
                "This also stops DNS rebinding. Below are programs in Python and Node.js, a script to test your server, and a proved library for Rattle."),
        body=f"""<h2>What can a website do to localhost?</h2>
<p>A page that you open can tell your browser to send requests to <code>http://localhost:8080</code>. Your browser runs on your computer, so a firewall against the outside does not stop it. There are two cases.</p>
<p><strong>The plain request.</strong> The page sends a <code>GET</code>, or a <code>POST</code> that a form could send too. The browser <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS#simple_requests">does not ask your server first</a>. The page cannot read the answer, but your server has done the work. If the request deletes a file, the file is gone. For a <code>POST</code> with the type <code>application/json</code> the browser asks first. So also refuse every other type if you expect JSON.</p>
<p><strong>DNS rebinding.</strong> Here the page can read the answers too. It works like this:</p>
<ol>
  <li>You open <code>http://evil.example:8080</code>. The name leads to the attacker's server, which sends a page.</li>
  <li>The attacker changes the address of the name to <code>127.0.0.1</code>.</li>
  <li>The page asks <code>http://evil.example:8080/</code> again. The request now goes to your own computer, to your server on port 8080.</li>
  <li>For the browser, this is still the same site. So the page may read the answer.</li>
</ol>
<p>You can see it without a browser. In an empty folder, start the small web server of Python, which has no such check:</p>
{code(r'''python3 -m http.server 8081 --bind 127.0.0.1''')}
<p>In a second terminal, let curl believe that <code>evil.example</code> is your computer:</p>
{code(r'''curl -s -o /dev/null -w '%{http_code}\n' --resolve evil.example:8081:127.0.0.1 http://evil.example:8081/''')}
<p>It prints <code>200</code>. With the programs below on that port, it prints <code>403</code>.</p>

<h2>What does the MCP specification demand?</h2>
<p>The <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http">version of 28 July 2026</a> says three things about servers that speak HTTP:</p>
<ul>
  <li>They <strong>must</strong> validate the <code>Origin</code> header on all incoming connections. If it is there and invalid, they must answer <code>403</code>.</li>
  <li>If they run locally, they <strong>should</strong> bind only to <code>127.0.0.1</code>, and not to <code>0.0.0.0</code>.</li>
  <li>They <strong>should</strong> have proper authentication for all connections.</li>
</ul>
<p>It does not say there how to validate, and it does not speak of <code>Host</code> there. In this version each message is a <code>POST</code>, and browsers send <code>Origin</code> with every <code>POST</code>. So a list of origins already stops rebinding at the MCP address itself. Check <code>Host</code> too. It also covers <code>GET</code>, which older versions of MCP use, and every other page of your server.</p>
<p>If your server talks over stdio, it has no port, and this page is not about it.</p>

<h2>Why not compare Origin with Host?</h2>
<p>It looks like a good check without a list, and it fails in just the case that matters:</p>
{code(r'''def looks_safe(host, origin):
    return origin == "http://" + host

print(looks_safe("evil.example:8080", "http://evil.example:8080"))''')}
<p>This prints <code>True</code>. After rebinding, both headers have the name of the attacker. Only a list that you wrote knows that this is not your server.</p>
<p>Each check alone has a hole:</p>
<ul>
  <li><strong>Only <code>Host</code>:</strong> a page of another site can ask <code>http://localhost:8080</code> without any trick. Then <code>Host</code> is right.</li>
  <li><strong>Only <code>Origin</code>:</strong> after rebinding, a <code>GET</code> goes to the page's own site, and browsers send no <code>Origin</code> with it.</li>
</ul>
<p>Compare the whole value, with the port. <code>http://localhost.evil.example</code> starts with <code>http://localhost</code>.</p>

<h2>A program in Python</h2>
<p>This needs only Python's own library. Save it as <code>gate.py</code>:</p>
{code(r'''"""gate.py PORT: a local server that refuses requests from other websites."""
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAMES = ("localhost", "127.0.0.1", "[::1]")
ORIGINS = ()  # Pages elsewhere that may call you, such as "https://app.example". Never "null".
OTHER_SITE = (403, "from another site")


def refusal(port, hosts, origins, sites):
    """None if the request may go on, or else a status and a reason. Takes lists with all values of the three headers."""
    right_hosts = [f"{name}:{port}" for name in NAMES]
    right_origins = [f"http://{host}" for host in right_hosts]
    if port == 80:  # Browsers leave the usual port out.
        right_hosts += NAMES
        right_origins = [f"http://{name}" for name in NAMES]
    if len(hosts) != 1:
        return 400, "there must be one Host"
    if hosts[0].lower() not in right_hosts:
        return 403, "wrong Host"
    if len(origins) > 1 or (origins and origins[0] not in (*right_origins, *ORIGINS)):
        return 403, "wrong Origin"
    if not origins and sites not in ([], ["same-origin"], ["none"]):
        return OTHER_SITE
    return None


class Gate:
    """For ASGI: app = Gate(app, 8080). It must be the outermost layer."""

    def __init__(self, app, port):
        self.app, self.port = app, port

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            return await self.app(scope, receive, send)

        def every(name):
            return [value.decode("latin-1") for key, value in scope["headers"] if key.lower() == name]

        why = refusal(self.port, every(b"host"), every(b"origin"), every(b"sec-fetch-site"))
        if why is None:
            await self.app(scope, receive, send)
        elif scope["type"] == "websocket":
            await receive()
            await send({"type": "websocket.close"})  # Before it is accepted, this means status 403.
        else:
            await send({"type": "http.response.start", "status": why[0], "headers": [(b"content-type", b"text/plain")]})
            await send({"type": "http.response.body", "body": why[1].encode()})


class Handler(BaseHTTPRequestHandler):
    """For the server in Python's own library."""

    def parse_request(self):  # Runs before do_GET, do_POST and all others.
        if not super().parse_request():
            return False
        every = [[value.strip(" \t") for value in self.headers.get_all(name, [])] for name in ("Host", "Origin", "Sec-Fetch-Site")]
        why = refusal(self.server.server_port, *every)
        if why:
            self.send_error(*why)
        return why is None

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"hello\n")

    do_POST = do_GET


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()''')}
<p>Start it with <code>python3 gate.py 8080</code>. The function <code>refusal</code> decides. The class <code>Gate</code> puts it before an ASGI application, also for WebSockets. The class <code>Handler</code> shows it with the small server of Python, which is good for a test and <a href="https://docs.python.org/3/library/http.server.html">not made for production</a>. The names on the list must be in small letters.</p>

<h2>The same in Node.js</h2>
<p>This needs Node.js 18.3 or newer and no packages. Save it as <code>gate.mjs</code>:</p>
{code(r'''// gate.mjs: refuses requests from other websites to a local server.
const NAMES = ["localhost", "127.0.0.1", "[::1]"];
const ORIGINS = []; // Pages elsewhere that may call you, such as "https://app.example". Never "null".
export const OTHER_SITE = [403, "from another site"];

// Null if the request may go on, or else a status and a reason. Takes arrays with all values of the three headers.
export function refusal(port, hosts, origins, sites) {
  const names = NAMES.map((name) => `${name}:${port}`);
  const usual = port === 80; // Browsers leave the usual port out.
  const rightHosts = usual ? [...names, ...NAMES] : names;
  const rightOrigins = [...(usual ? NAMES : names).map((host) => `http://${host}`), ...ORIGINS];
  if (hosts.length !== 1) return [400, "there must be one Host"];
  if (!rightHosts.includes(hosts[0].toLowerCase())) return [403, "wrong Host"];
  if (origins.length > 1) return [403, "wrong Origin"];
  if (origins.length === 1) return rightOrigins.includes(origins[0]) ? null : [403, "wrong Origin"];
  if (sites.length === 0) return null;
  return sites.length === 1 && ["same-origin", "none"].includes(sites[0]) ? null : OTHER_SITE;
}

export function check(port, request) {
  const all = request.headersDistinct; // Not request.headers, which drops a second Host.
  return refusal(port, all.host ?? [], all.origin ?? [], all["sec-fetch-site"] ?? []);
}

// The form (request, response, next) is the one that Connect and Express use.
export function gate(port) {
  return (request, response, next) => {
    const why = check(port, request);
    if (!why) return next();
    response.writeHead(why[0], { "content-type": "text/plain", connection: "close" });
    response.end(`${why[1]}\n`);
  };
}''')}
<p>And this is a server that uses it, <code>server.mjs</code>. Start it with <code>node server.mjs 8080</code>:</p>
{code(r'''// node server.mjs PORT
import { createServer } from "node:http";
import { check, gate } from "./gate.mjs";

const port = Number(process.argv[2]);
const first = gate(port);

const server = createServer((request, response) => {
  first(request, response, () => response.end("hello\n"));
});

// A WebSocket does not come through the function above.
server.on("upgrade", (request, socket) => {
  const why = check(port, request) ?? [501, "no WebSocket here"]; // Call your WebSocket library here instead of 501.
  socket.end(`HTTP/1.1 ${why[0]} Refused\r\nconnection: close\r\n\r\n${why[1]}\n`);
});

server.listen(port, "127.0.0.1");''')}
<p>The line with <code>headersDistinct</code> matters. Node <a href="https://nodejs.org/docs/latest-v24.x/api/http.html#messageheaders">drops a second <code>Host</code></a> from <code>request.headers</code>, so you would not see that there were two.</p>

<h2>What did we test?</h2>
<p>Both programs decide like our library below does for <code>local(port)</code>, with any port from 1 to 65535. We compared them with the model in <a href="{CORE}/blob/v0.25.0/localgate/tests/reference.py">the library's tests</a> on 300,015 generated requests, of which 166,001 were different ones. There was no difference, with Python 3.9.6, 3.12.14 and 3.15.3 and with Node.js 18.20.8, 20.20.2, 22.24.0, 24.20.0 and 24.24.0. Then we sent 20,000 requests over real connections to each of these servers, and the status was always the expected one.</p>
<p>We called <code>Gate</code> with requests in the form that ASGI prescribes, and did not run it behind a real ASGI server. We did not run <code>gate</code> in Express.</p>

<h2>Requests without an Origin</h2>
<p>Do not refuse them all. <code>curl</code> sends none, and MCP clients outside a browser usually send none either. A browser sends none if you type the address of your dashboard.</p>
<p>But links, images and scripts of other websites come without <code>Origin</code> too. For these, browsers send <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site"><code>Sec-Fetch-Site</code></a>. Let <code>same-origin</code> and <code>none</code> through, and refuse <code>cross-site</code> and <code>same-site</code>. If the header is missing, go on. What it does not do:</p>
<ul>
  <li><strong>It does not help against rebinding.</strong> For the browser, the page asks its own site. Only <code>Host</code> shows it.</li>
  <li><strong>It is not sent to every address.</strong> Browsers send it to https, and to <code>localhost</code>, <code>127.0.0.1</code> and <code>[::1]</code>. They do not send it to a name such as <code>http://box.lan</code>.</li>
  <li><strong><code>none</code> is no proof that you typed the address.</strong> A link in a mail program has it too.</li>
</ul>
<p>So a <code>GET</code> must never change anything. If your server needs no <code>GET</code>, refuse it. The MCP version of 28 July 2026 says that servers should <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http#earlier-streamable-http-revisions">answer it with <code>405</code></a> if they support no older version.</p>

<h2>What about CORS?</h2>
<p>CORS does not protect your server. It is a way to let other pages in. Without it, a page of another site cannot read your answers, but its simple requests still arrive.</p>
<p>If a web page elsewhere has to call your server, put its origin into <code>ORIGINS</code>. The browser then also wants an answer to a question that it sends first, the preflight. It is an <code>OPTIONS</code> request. This server answers it for one page, here <code>https://app.example</code>:</p>
{code(r'''// node cors.mjs PORT
import { createServer } from "node:http";
import { gate } from "./gate.mjs";

const APP = "https://app.example"; // Put it into ORIGINS in gate.mjs too.
const port = Number(process.argv[2]);
const first = gate(port);

createServer((request, response) => first(request, response, () => {
  response.setHeader("vary", "Origin");
  if (request.headers.origin === APP) {
    response.setHeader("access-control-allow-origin", APP);
    if (request.method === "OPTIONS") {
      response.writeHead(204, {
        "access-control-allow-methods": "POST",
        "access-control-allow-headers": "content-type, authorization, mcp-protocol-version, mcp-method, mcp-name",
      });
      return response.end();
    }
  }
  // Ask for the token here, and then do your work.
  response.end("hello\n");
})).listen(port, "127.0.0.1");''')}
<ul>
  <li><strong>The order matters.</strong> First the gate, then CORS, then the token, because a preflight never carries the token.</li>
  <li><strong>Never send <code>*</code>, and never send back whatever <code>Origin</code> came in.</strong> Then every website can read the answers.</li>
  <li>The last three header names are those that MCP wants <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http#request-metadata">with a request</a>. Add your own if you use more.</li>
</ul>
<p>We tried this server with curl, and not with a page in a browser.</p>

<h2>Ask for a token too</h2>
<p>All of this is about browsers. Any other program can write any header, so <code>Host: localhost:8080</code> proves nothing. Other programs and other users of the same computer reach the port as well.</p>
<p>So make a random token when the server is installed or started, and give it to the client. One of these makes one:</p>
{code(r'''python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
node -p 'require("node:crypto").randomBytes(32).toString("base64url")' ''')}
<p>The client sends it as <code>Authorization: Bearer ...</code>. Compare it with <a href="https://docs.python.org/3/library/secrets.html#secrets.compare_digest"><code>secrets.compare_digest</code></a> or <a href="https://nodejs.org/docs/latest-v24.x/api/crypto.html#cryptotimingsafeequala-b"><code>crypto.timingSafeEqual</code></a>, and answer <code>401</code> if it is wrong. Do not put it into the address, because addresses end up in logs.</p>

<h2>Mistakes that undo the check</h2>
<ul>
  <li><strong>A proxy that writes its own <code>Host</code>.</strong> nginx does this <a href="https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header">unless you tell it not to</a>. So do proxies of development servers with <a href="https://github.com/http-party/node-http-proxy#options"><code>changeOrigin: true</code></a>. Then each request seems to ask for <code>localhost</code>, and rebinding works again. In nginx, write <code>proxy_set_header Host $http_host;</code> and use the name and port outside in your list. Or make the check in the proxy. We have this from the documentation and did not run nginx. Do not take the name from <code>X-Forwarded-Host</code>, because anybody can write it.</li>
  <li><strong><code>0.0.0.0</code>.</strong> This opens the port to your whole network, and everybody there can write the right <code>Host</code>. Bind to <code>127.0.0.1</code>.</li>
  <li><strong>Containers.</strong> Inside a container the server has to listen on all addresses. So publish the port <a href="https://docs.docker.com/engine/network/port-publishing/">on the loopback address only</a>, as in <code>docker run -p 127.0.0.1:8080:8080</code>. With <code>-p 8080:8080</code> the port is open to others. Check against the port outside. Docker warns that before version 28.0.0, machines in the same network segment could reach such a port anyway. We ran no container for this.</li>
  <li><strong><code>null</code> on the list.</strong> Any website can send <code>Origin: null</code>, from a frame with the attribute <code>sandbox</code>. If your own forms send it, look at your referrer policy. With <code>no-referrer</code>, browsers <a href="https://fetch.spec.whatwg.org/#origin-header">write <code>null</code></a> for a form with <code>POST</code>. <a href="https://github.com/helmetjs/helmet">helmet</a> sets this policy by default. Use <code>same-origin</code>.</li>
  <li><strong>All extensions on the list.</strong> List the one that you need, such as <code>chrome-extension://</code> with its id. In Firefox the id is <a href="https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Chrome_incompatibilities">another one in each browser</a>, so let the user enter it. An extension with the right to read <code>localhost</code> can send a <code>GET</code> without <code>Origin</code>. This check does not stop it, and the token does.</li>
  <li><strong>A check that comes too late.</strong> It has to run before everything else, on every path, for <code>OPTIONS</code> and before you accept a WebSocket. CORS does not apply to WebSockets, so there the check is all you have.</li>
</ul>

<h3>The way back from a login</h3>
<p>With OAuth, the login page sends the browser back to an address such as <code>http://localhost:8080/callback</code>. This comes from another site, so the check refuses it. Do not leave the check out for this path, because then nobody looks at <code>Host</code>. Ignore only the one reason, and only here. In <code>gate.py</code>, put this before <code>if why:</code></p>
{code(r'''        if why == OTHER_SITE and self.command == "GET" and self.path.split("?")[0] == "/callback":
            why = None  # Now check state.''')}
<p><code>OTHER_SITE</code> is the last of the reasons, so <code>Host</code> was right and there was no <code>Origin</code>. Then compare <code>state</code> with the value that you sent, as OAuth demands. <a href="../find-the-authorization-server-of-an-mcp-server/">One guide</a> shows what else an MCP client checks there, and <a href="../check-oauth-redirect-uris-and-pkce/">another one</a> is about the login server on the other side.</p>

<h2>Do browsers not stop this themselves?</h2>
<p>Partly, and more than before. <a href="https://developer.chrome.com/release-notes/142">Chrome since version 142</a> and <a href="https://www.firefox.com/en-US/firefox/153.0/releasenotes/">Firefox since version 153</a> ask you before a public website may reach programs on your computer. This is called <a href="https://wicg.github.io/local-network-access/">Local Network Access</a>. It looks at the address that the browser really connects to, so it also works against rebinding. Do not rely on it alone:</p>
<ul>
  <li><strong>One click on Allow ends it</strong> for that website.</li>
  <li><strong>Links are not covered in Chrome.</strong> The draft of 30 December 2026 says that Chromium applies the rule to frames, and not yet to a whole page that opens your address.</li>
  <li><strong>Not every browser has it.</strong> In WebKit, the base of Safari, we found <a href="https://bugs.webkit.org/show_bug.cgi?id=250607">work on it</a> and no release that says it is on. Old versions stay in use too.</li>
  <li><strong>It is about pages from outside.</strong> A page that another program serves on your own computer is a different case.</li>
</ul>

<h2>Your SDK or dev server may have a setting</h2>
<p>We read the source or the documents of these versions on 2 January 2027, and did not run them. "On" means that it works without any setting if the server is bound to <code>127.0.0.1</code>.</p>
<ul>
  <li><strong><a href="https://github.com/modelcontextprotocol/python-sdk/blob/v2.4.1/docs/run/deploy.md">MCP Python SDK 2.4.1</a>:</strong> on, for <code>Host</code> and <code>Origin</code>. It answers <code>421</code> for a wrong <code>Host</code>. Another <code>host=</code>, such as <code>0.0.0.0</code>, turns it off. Then give <code>transport_security=TransportSecuritySettings(allowed_hosts=[...], allowed_origins=[...])</code>.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/docs/serving/express.md">MCP TypeScript SDK 2.6.0</a>:</strong> on, for both, if you use <code>createMcpExpressApp</code>, or the same for Hono or Fastify. For <code>0.0.0.0</code>, set <code>allowedHosts</code> and <code>allowedOrigins</code>. <code>createMcpHandler</code> alone checks neither. With <code>node:http</code>, call <a href="https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/packages/middleware/node/README.md"><code>localhostHostValidation()</code> and <code>localhostOriginValidation()</code></a>. In version 1.32.3, <code>createMcpExpressApp</code> checks only <code>Host</code>.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/go-sdk/blob/v1.9.1/mcp/streamable.go">MCP Go SDK 1.9.1</a>:</strong> on for <code>Host</code>, unless you set <code>DisableLocalhostProtection</code>. For <code>Origin</code>, its comments tell you to wrap the handler with <a href="https://pkg.go.dev/net/http#CrossOriginProtection"><code>http.NewCrossOriginProtection()</code></a>.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/rust-sdk/blob/rmcp-v3.17.1/crates/rmcp/src/transport/streamable_http_server/tower.rs">MCP Rust SDK, rmcp 3.17.1</a>:</strong> on for <code>Host</code>, with <code>allowed_hosts</code>. Turn the check of <code>Origin</code> on with <code>with_allowed_origins</code> or <code>enforce_origin_validation</code>.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/kotlin-sdk/blob/0.17.2/kotlin-sdk-server/src/commonMain/kotlin/io/modelcontextprotocol/kotlin/sdk/server/KtorServer.kt">MCP Kotlin SDK 0.17.2</a>:</strong> on, for both, by <code>enableDnsRebindingProtection</code>. If you set <code>allowedHosts</code>, set <code>allowedOrigins</code> too, or <code>Origin</code> is not checked.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/java-sdk/blob/v2.2.1/docs/server.md#http-transport-security">MCP Java SDK 2.2.1</a>:</strong> you turn the check of <code>Host</code> on. Give <code>httpHeaderValidator</code> a <code>DefaultServerTransportSecurityValidator</code> with <code>allowedHost</code> and <code>allowedOrigin</code>.</li>
  <li><strong><a href="https://github.com/modelcontextprotocol/csharp-sdk/blob/v2.5.0/docs/concepts/transports/transports.md#host-name-validation">MCP C# SDK 2.5.0</a>:</strong> set <code>"AllowedHosts": "localhost;127.0.0.1;[::1]"</code> in the settings of ASP.NET Core. This is for <code>Host</code> only.</li>
  <li><strong><a href="https://vite.dev/config/server-options#server-allowedhosts">Vite</a> and <a href="https://webpack.js.org/configuration/dev-server/#devserverallowedhosts">webpack-dev-server</a>:</strong> both have <code>allowedHosts</code>. Add names to the list. Never set it to <code>true</code> in Vite or to <code>"all"</code> in webpack, because both documents say that this allows DNS rebinding.</li>
  <li><strong><a href="https://nextjs.org/docs/app/api-reference/config/next-config-js/allowedDevOrigins">Next.js</a>:</strong> <code>allowedDevOrigins</code> lists the other names that may ask the development server.</li>
</ul>
<p>Some of these accept any port of <code>localhost</code>, among them the Python, TypeScript and Kotlin SDKs. Then a page of another program on your computer may call your server. Our programs accept only their own port.</p>

<h2>Test your own server in a minute</h2>
<p>Save this as <code>check.sh</code>. It only sends requests to <code>127.0.0.1</code>:</p>
{code(r'''# sh check.sh PORT [PATH [more arguments for curl]]
port=$1 path=${2:-/}
shift; [ $# -gt 0 ] && shift

try() {
  want=$1 what=$2; shift 2
  got=$(curl -s -o /dev/null -m 5 -w '%{http_code}' "$@" "http://127.0.0.1:$port$path")
  echo "$got, expected $want: $what"
}

try "your own answer" "a program on this computer" "$@"
try "your own answer" "your own page" "$@" -H "Origin: http://127.0.0.1:$port" -H "Sec-Fetch-Site: same-origin"
try 403 "DNS rebinding" "$@" -H "Host: evil.example:$port"
try 403 "DNS rebinding, with Origin" "$@" -H "Host: evil.example:$port" -H "Origin: http://evil.example:$port"
try 403 "another website" "$@" -H "Origin: https://evil.example"
try 403 "a name that starts like yours" "$@" -H "Origin: http://localhost.evil.example:$port"
try 403 "another port of localhost" "$@" -H "Origin: http://localhost:1"
try 403 "a sandboxed frame" "$@" -H "Origin: null"
try 403 "a link or an image, without Origin" "$@" -H "Sec-Fetch-Site: cross-site"
try 403 "a preflight of another website" "$@" -X OPTIONS -H "Origin: https://evil.example" -H "Access-Control-Request-Method: POST"
try 403 "a WebSocket of another website" -H "Origin: https://evil.example" -H "Connection: Upgrade" -H "Upgrade: websocket" \
  -H "Sec-WebSocket-Version: 13" -H "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ=="
try 400 "no Host" "$@" -H "Host:"''')}
<p>For a dashboard run the first line. For an MCP server, run the second one with your own path:</p>
{code(r'''sh check.sh 8080
sh check.sh 8080 /mcp -X POST -H "Content-Type: application/json" -d '{}' ''')}
<p>Each line shows the status that came back and the one that is right. Our two servers give this, for both commands:</p>
{code(r'''200, expected your own answer: a program on this computer
200, expected your own answer: your own page
403, expected 403: DNS rebinding
403, expected 403: DNS rebinding, with Origin
403, expected 403: another website
403, expected 403: a name that starts like yours
403, expected 403: another port of localhost
403, expected 403: a sandboxed frame
403, expected 403: a link or an image, without Origin
403, expected 403: a preflight of another website
403, expected 403: a WebSocket of another website
400, expected 400: no Host''')}
<ul>
  <li><strong>The first two lines</strong> show your server's own answer. That can also be <code>400</code>, <code>401</code>, <code>404</code> or <code>405</code>. If it is <code>403</code> in both, the script says nothing about your check, because your server refuses everything.</li>
  <li><strong><code>421</code> in place of <code>403</code></strong> for a wrong <code>Host</code> is fine too.</li>
  <li><strong>Another status where <code>403</code> is expected</strong> means that your check did not stop the request. If your server asks for a token, add <code>-H "Authorization: Bearer ..."</code> to the command, or you see only <code>401</code>.</li>
  <li><strong><code>000</code></strong> means that there was no answer. Is the port right?</li>
</ul>
<p>Then look at the address that the server listens on. This works on macOS, and on Linux if <code>lsof</code> is installed:</p>
{code(r'''lsof -nP -iTCP:8080 -sTCP:LISTEN''')}
<p>It should say <code>127.0.0.1:8080</code> or <code>[::1]:8080</code>, and not <code>*:8080</code>.</p>

<h2>With a proved library in Rattle</h2>
<p><a href="https://github.com/anthropics/rattle">Rattle</a> is a language whose compiler checks proofs about your code. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <a href="{CORE}/tree/v0.25.0/localgate">localgate</a> is in Core from version 0.25.0. This is a whole program:</p>
{code(r'''#![total]

use stack_localgate::{Refusal, Request, admit, local};

ghost { use Rattle.stack_localgate.specs as gate };
ghost { from Rattle.stack_localgate.specs.Lemmas.Local use local_policy };

/// The status for a request to the server on this port, where 200 means to go on. Proved from the contract of `admit`.
fn status(port: u16, request: &Request<'_>) -> u16
    ensures admitted { result ≡ 200 → gate.Admitted (local_policy port) request.now }
    ensures complete { gate.Admitted (local_policy port) request.now → result ≡ 200 }
    ensures refused { (why : _) → gate.Reason why (local_policy port) request.now → result ≡ specs.answer why }
{
    match admit(&local(port), request) {
        Ok(()) => 200, // Go on.
        Err(Refusal::NoHost) => 400,
        Err(Refusal::ManyHosts) => 400,
        // Your own mistake, such as port 0.
        Err(Refusal::BadPolicy) => 500,
        Err(_) => 403,
    }
}

fn main() -> u8 {
    let own = status(8080, &Request { hosts: &[b"localhost:8080"], origins: &[], sites: &[] });
    let rebound = status(8080, &Request { hosts: &[b"evil.example:8080"], origins: &[b"http://evil.example:8080"], sites: &[] });
    if own == 200 && rebound == 403 { 0 } else { 1 }
}''')}
<p>The lines with <code>ensures</code> are the contract. The table <code>specs.answer</code> and the proof are in <a href="{CORE}/tree/v0.25.0/localgate/tests">the tests of localgate</a>, in <code>specs/Lib.antt</code> and <code>proofs/Lib.antt</code>. Copy both, and in the proof write the name of your program in place of <code>localgate_vectors</code>. Without the contract, the function runs too, and then nothing is proved about your own code.</p>
<p>Your server has to give the library every value of the three headers, one item for each line of the request. For other names or other pages, write a <code>Policy</code> in place of <code>local(port)</code>.</p>
<p>To start from a finished project, with its proof, run:</p>
{code(f'''{INSTALL}
rattle-stack setup gate --with localgate''')}
<p>Its <code>local_status</code> takes the port and the three lists and returns the status. Its <code>local_status_with</code> also takes the origins of pages that may call your server.</p>

<h2>What the proof says</h2>
<p>For every port and every request, and not only for the ones that we tried:</p>
<ul>
  <li><strong><code>admitted</code>:</strong> if the status is 200, then the request is admitted by our <a href="{CORE}/blob/v0.25.0/localgate/specs/Defs.antt">written definition</a>. There is one <code>Host</code>, and it is one of the three names with this port. The <code>Origin</code> is one of the three too, or it is missing and <code>Sec-Fetch-Site</code> does not speak against it.</li>
  <li><strong><code>complete</code>:</strong> each request that is admitted gets 200. So the function does not refuse a good one.</li>
  <li><strong><code>refused</code>:</strong> each reason gets its status from the table, 400, 403 or 500.</li>
</ul>
<p>We let a wrong <code>Host</code> through on purpose, and the prover refused the program. For the listing above we ran the quick check of the proofs, which Rattle calls a trial, and it passed. We have not run a full build of this listing alone.</p>

<h2>What the proof does not say</h2>
<ul>
  <li><strong>Nothing about your server.</strong> That it asks <code>status</code> first, for each request, and passes the headers on unchanged, is up to you. So are the address that it listens on and the token.</li>
  <li><strong>Nothing about browsers.</strong> What they send is tested and not proved. <a href="{CORE}/blob/v0.25.0/localgate/README.md#check-the-examples">We tried</a> Chrome for Testing 156 and Firefox 161 with pages of other sites, of other ports and after rebinding. None of their requests was admitted to the three names. We did not try Safari or phones.</li>
  <li><strong>Nothing about the two programs in Python and Node.js.</strong> They are tested against the model, and not proved.</li>
</ul>
<p>We attacked the library before its release, with 103 wrong programs and definitions. The prover refused 94. Of the 9 that it accepted, 5 passed an example whose contract said too little, 3 were wrong definitions with code that agreed, and 1 was harmless. The first 8 are fixed. <a href="{CORE}/blob/v0.25.0/docs/contract-attacks/round-16.md">The report</a> also has the mistakes in our own advice, such as the proxy and the login above. No independent review. Rattle is a research toolchain, and nobody has audited the library.</p>""",
    ),
    dict(
        slug="check-oauth-redirect-uris-and-pkce",
        question="How do I check redirect URIs and PKCE in my OAuth server?",
        summary="How an OAuth or MCP authorization server compares redirect URIs and checks PKCE, with functions in Python and Node.js to copy and a list of requests to test your server.",
        answer=("Compare the <code>redirect_uri</code> of a request with the registered ones as whole texts, byte for byte. There is one exception: for <code>http://127.0.0.1</code> and <code>http://[::1]</code>, the port may differ. "
                "If the redirect URI is wrong, show an error and never redirect to it. Ask for PKCE with <code>S256</code> in every authorization request, and store the challenge with the code. "
                "In the token request, refuse a missing <code>code_verifier</code> as you refuse a wrong one. "
                "Below are functions in Python and Node.js, a script to test your server, and a proved library for Rattle."),
        body=f"""<h2>What goes wrong with redirect URIs?</h2>
<p>After the login, your server sends the browser to the redirect URI with a code. Whoever gets the code can try to turn it into a token. So an attacker makes a link to your real login page and puts another redirect URI into it. If your server accepts that URI, the code goes to the attacker.</p>
<p>In these examples, the client has registered <code>https://good.example/cb</code>. Each mistake was found in real software, and each one is public and fixed.</p>
<ul>
  <li><strong>Only the start is compared.</strong> <code>https://good.example.evil.example/</code> starts with <code>https://good.example</code>. Medplum compared with <code>startsWith</code> in one place (<a href="https://github.com/advisories/GHSA-m44r-7c5h-m6mj">CVE-2026-53728</a>, fixed in 5.1.6).</li>
  <li><strong>A wildcard.</strong> The pattern <code>https://*.good.example/cb</code> also fits <code>https://evil.example/x.good.example/cb</code> if the star may stand for a slash. This was so in an experimental part of Backstage, in its package auth-backend (<a href="https://github.com/advisories/GHSA-38hq-7x33-php4">CVE-2026-73563</a>, fixed in 0.29.2). Even with a careful star, one lost subdomain is enough.</li>
  <li><strong>Only the host is compared.</strong> Then <code>https://good.example/any/other/page</code> passes. If that page sends people on, or gives its address to others, the code leaks. Ech0 compared only scheme and host (<a href="https://github.com/advisories/GHSA-p64j-f4x9-wq66">GHSA-p64j-f4x9-wq66</a>, fixed in May 2026).</li>
  <li><strong>User info.</strong> In <code>https://good.example@evil.example/cb</code>, the host is <code>evil.example</code>. What stands before the <code>@</code> is a user name. This got past the check in Pocket ID (<a href="https://github.com/advisories/GHSA-9h33-g3ww-mqff">CVE-2026-28512</a>, fixed in 2.3.1) and in Keycloak (<a href="https://github.com/advisories/GHSA-mpwq-j3xf-7m5w">CVE-2023-6291</a>, fixed in 23.0.3). Keycloak had decoded the address once more before the check, so it did not check what the browser got.</li>
  <li><strong>Names that start with <code>localhost</code>.</strong> Anybody can own the name <code>localhost.evil.example</code>. Hoppscotch looked only for the start <code>http://localhost</code> (<a href="https://github.com/hoppscotch/hoppscotch/security/advisories/GHSA-7fg7-wx5q-6m3v">CVE-2026-34931</a>, fixed in 2026.3.0).</li>
  <li><strong>Too much freedom for your own computer.</strong> Different ports are allowed there, as the next part says. In the Go library fosite, the query could differ too, and <code>http://127.0.0.1/callback</code> passed for a client that had registered only an https address (<a href="https://github.com/advisories/GHSA-rfq3-w54c-f9q5">CVE-2020-15233</a>, fixed in 0.34.1).</li>
  <li><strong>A scheme that runs code.</strong> If <code>javascript:</code> may be registered, and your consent page opens the redirect URI, then the script runs in your own site. Better Auth had this in two plugins (<a href="https://github.com/advisories/GHSA-86j7-9j95-vpqj">GHSA-86j7-9j95-vpqj</a>, fixed in 1.6.13).</li>
</ul>

<h2>How do I compare them?</h2>
<p>As texts, and as whole texts. <a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.1.3">RFC 9700</a>, the current advice on OAuth security, demands that the two are equal. The <a href="https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-4.1.1">draft of OAuth 2.1</a> adds: with capital and small letters different, and "with no normalization applied". The <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#open-redirection">MCP specification</a> of 28 July 2026 says that authorization servers must validate exact redirect URIs against values that were registered before.</p>
<p>So none of these passes for <code>https://good.example/cb</code>: <code>https://good.example/cb/</code>, <code>https://good.example/CB</code>, <code>https://good.example:443/cb</code>, <code>https://good.example/cb?a=b</code>. If a client needs two addresses, it registers two. If it wants to remember something for the time after the login, it uses <code>state</code>.</p>
<p>Decode the parameters of the request once, as for every form, and compare then. Do not decode them a second time.</p>
<p><strong>Look at the text when a client registers it, too.</strong> A bad entry in your list makes the best comparison useless. The functions below accept three kinds:</p>
<ul>
  <li><strong>https</strong>, with any host. No fragment, which is the part after <code>#</code> (<a href="https://www.rfc-editor.org/rfc/rfc6749#section-3.1.2">RFC 6749, 3.1.2</a>), and no user info.</li>
  <li><strong>http only on the computer of the person</strong>: <code>127.0.0.1</code>, <code>[::1]</code> or <code>localhost</code>. This is for native apps, which means programs on a computer or a phone (<a href="https://www.rfc-editor.org/rfc/rfc9700#section-2.6">RFC 9700, 2.6</a>).</li>
  <li><strong>The own scheme of an app</strong>, such as <code>com.example.app:/cb</code>. It must have a dot, because it is a domain name in reverse order (<a href="https://www.rfc-editor.org/rfc/rfc8252#section-8.4">RFC 8252, 8.4</a>). This refuses <code>javascript:</code> and <code>data:</code> too. For MCP you do not need this kind, because <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#communication-security">the specification</a> allows only <code>localhost</code> and https.</li>
</ul>

<h3>The one exception: the port on your own computer</h3>
<p>A command line tool opens a small server for the way back from the login. It takes any port that is not in use, so it cannot know the port when it registers. For this, <a href="https://www.rfc-editor.org/rfc/rfc8252#section-7.3">RFC 8252, 7.3</a> says that the server <strong>must</strong> allow any port for <code>http://127.0.0.1</code> and <code>http://[::1]</code>. Everything else must still be the same. So an entry <code>http://127.0.0.1/cb</code> lets <code>http://127.0.0.1:51004/cb</code> through, and not <code>http://127.0.0.1:51004/cb?a=b</code> or <code>http://[::1]:51004/cb</code>.</p>
<p><strong>What about <code>localhost</code>?</strong> That section speaks only of the two addresses, and <a href="https://www.rfc-editor.org/rfc/rfc8252#section-8.3">8.3</a> does not recommend the name, because a wrong setting can make it lead somewhere else. RFC 9700 speaks of "localhost redirection URIs" and points to the same section. Servers differ. Microsoft Entra ID <a href="https://learn.microsoft.com/en-us/entra/identity-platform/reply-url#localhost-exceptions">ignores the port for <code>localhost</code></a>. Our functions accept <code>localhost</code> only with the registered port. So tell the makers of tools to register <code>http://127.0.0.1/cb</code>. If you have to let the name use any port, compare the whole host, and only for native apps that use PKCE.</p>

<h2>What do I do after a wrong redirect URI?</h2>
<p>Show an error page on your own server, and stop. <a href="https://www.rfc-editor.org/rfc/rfc6749#section-4.1.2.1">RFC 6749</a> says that you must not redirect to the wrong URI, also not with an error. Do not offer a button "back to the app" either. Else anybody can write a link that starts with your address and ends at their page. Do the same if you do not know the client.</p>
<p>All other errors, such as missing PKCE, do go to the client at its redirect URI, with <code>error=invalid_request</code>. Clients that register themselves need more care, as you see below. So <strong>the order matters</strong>: first the client, then the redirect URI, then the rest. Authlib looked at another parameter first in two places, and sent that error to a URI that nobody had checked (<a href="https://github.com/advisories/GHSA-r95x-qfjj-fjj2">CVE-2026-44681</a>, fixed in 1.6.12 and 1.7.1).</p>

<h2>What does PKCE protect against?</h2>
<p>PKCE ties a code to the program that asked for it. It works like this (<a href="https://www.rfc-editor.org/rfc/rfc7636">RFC 7636</a>):</p>
<ol>
  <li>For each login, the client makes a new random secret, the <code>code_verifier</code>.</li>
  <li>It sends only the SHA-256 hash of it with the authorization request. This is the <code>code_challenge</code>. Your server stores it with the code.</li>
  <li>To get the token, the client sends the secret itself. Your server makes the hash again and compares.</li>
</ol>
<p>This helps in two cases. <strong>Somebody steals a code</strong>, for example another app on the same phone: without the secret, the code is worth nothing. <strong>Somebody slips a foreign code into the client of a victim</strong>: the client sends its own secret, which does not fit to that code.</p>
<p><strong>It does not repair a wrong check of the redirect URI.</strong> The attacker can write the link for the victim with a challenge of their own. Then they know the secret, and get the code too.</p>

<h3>Two ways to skip the check by mistake</h3>
<ul>
  <li><strong>The token request has no <code>code_verifier</code>, and the server checks only if there is one.</strong> Then whoever stole a code leaves it out. authentik had this (<a href="https://github.com/goauthentik/authentik/security/advisories/GHSA-fm34-v8xq-f2c3">CVE-2023-48228</a>, fixed in 2023.8.5 and 2023.10.4).</li>
  <li><strong>The authorization request had no <code>code_challenge</code>, and the server ignores the <code>code_verifier</code>.</strong> This is the downgrade attack in <a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.8">RFC 9700, 4.8</a>. The attacker starts a login, takes the challenge out, and slips the code to the victim's client. The client sends its secret, and nobody looks at it. So refuse a verifier when no challenge was stored. Downgrades of this kind were possible in authentik (<a href="https://github.com/advisories/GHSA-mrx3-gxjx-hjqj">CVE-2024-23647</a>, fixed in 2023.8.7 and 2023.10.7), in workers-oauth-provider, Cloudflare's library for MCP servers (<a href="https://github.com/advisories/GHSA-qgp8-v765-qxx9">CVE-2025-4144</a>, fixed in 0.0.5), and in Spring Authorization Server for clients with a secret (<a href="https://spring.io/security/cve-2024-22258">CVE-2024-22258</a>, fixed in 1.1.6 and 1.2.3).</li>
</ul>
<p>If you demand PKCE from everyone, both are easy: no challenge, no code. No verifier, no token. Public clients, which have no secret of their own, must use PKCE. For the others it is recommended (<a href="https://www.rfc-editor.org/rfc/rfc9700#section-2.1.1">RFC 9700, 2.1.1</a>). MCP clients must use it. The functions below demand it always.</p>

<h3>Refuse the method plain</h3>
<p>With <code>plain</code>, the challenge is the secret itself. Whoever sees the authorization request has it. The draft of OAuth 2.1 <a href="https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.5.2">forbids it</a>. And look out: in RFC 7636, a challenge <strong>without</strong> <code>code_challenge_method</code> <a href="https://www.rfc-editor.org/rfc/rfc7636#section-4.3">means <code>plain</code></a>. So accept only a request that says <code>S256</code>, and refuse one that names no method.</p>

<h2>Functions in Python</h2>
<p>This needs Python 3.9.5 or newer, and only its own library. Save it as <code>oauth_checks.py</code>:</p>
{code(r'''"""oauth_checks.py: what an authorization server checks on redirect URIs and PKCE."""
import base64
import hashlib
import ipaddress
import re

WEB = re.compile(
    r"(https?)://"
    r"(\[[0-9A-Fa-f:.]+\]|[a-z0-9.-]+)"  # The host. Capital letters would be a second way to write it.
    r"(?::([1-9][0-9]{0,4}))?"  # The port.
    r"(/[A-Za-z0-9._~!$&'()*+,;=:/%-]*)?"  # The path. There is no "@" and no "\" in it.
    r"(?:\?[A-Za-z0-9._~!$&()*+,;=:/?%-]*)?")  # The query. A "#" is allowed nowhere.
APP = re.compile(r"[a-z][a-z0-9-]*\.[a-z0-9.-]*:/(?!/)[A-Za-z0-9._~!$&'()*+,;=:/?%-]*")
BAD_PERCENT = re.compile(r"%(?![0-9A-Fa-f]{2})")
DOTS = re.compile(r"/(\.|%2[Ee]){1,2}(/|$)")  # Such as /../, which browsers take out.
LABEL = r"(?!-)[a-z0-9-]{1,63}(?<!-)"
NAME = re.compile(rf"(?=.{{1,253}}$){LABEL}(\.{LABEL})*")
NUMBER_LAST = re.compile(r"(.*\.)?([0-9]+|0x[0-9a-f]*)")  # Browsers read such a name as an address.
HOME = ("127.0.0.1", "[::1]", "localhost")
HOME_PORT = re.compile(r"^(http://127\.0\.0\.1|http://\[::1\]):[0-9]+")  # Not localhost.
VERIFIER = re.compile(r"[A-Za-z0-9._~-]{43,128}")
CHALLENGE = re.compile(r"[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]")  # The base64url text of 32 bytes.


class ShowError(Exception):
    """Show an error to the person. Never send them to this redirect URI."""


class TellClient(Exception):
    """The redirect URI is right, and PKCE is not. Redirect there with error=invalid_request."""


def good_host(host):
    try:
        if host.startswith("["):
            ipaddress.IPv6Address(host[1:-1])
        else:
            ipaddress.IPv4Address(host)
        return True
    except ValueError:
        return bool(NAME.fullmatch(host)) and not NUMBER_LAST.fullmatch(host)


def redirect_kind(uri):
    """"https", "loopback" or "private", or None if nobody may register this text."""
    if BAD_PERCENT.search(uri):
        return None
    if APP.fullmatch(uri):
        return "private"
    found = WEB.fullmatch(uri)
    if not found:
        return None
    scheme, host, port, path = found.groups()
    if int(port or 1) > 65535 or DOTS.search(path or ""):
        return None
    if scheme == "http":
        return "loopback" if host in HOME else None
    return "https" if good_host(host) else None


def may_register(native, uri):
    """native: you know that this client is an app on a phone or a computer."""
    kind = redirect_kind(uri)
    return kind == "https" or (native and kind is not None)


def redirect_allowed(registered, asked):
    """The same text, or the same but for the port if the host is 127.0.0.1 or [::1]."""
    if redirect_kind(asked) is None:
        return False
    return any(redirect_kind(entry) is not None and HOME_PORT.sub(r"\1", entry) == HOME_PORT.sub(r"\1", asked)
               for entry in registered)


def authorize(registered, redirect_uri, challenge, method):
    """An authorization request. Returns what to store with the code. None stands for a parameter that is missing."""
    if redirect_uri is None or not redirect_allowed(registered, redirect_uri):
        raise ShowError
    if challenge is None or method != "S256" or not CHALLENGE.fullmatch(challenge):
        raise TellClient
    return challenge


def redeem(stored, verifier, redirect_before, redirect_now, may_leave_out=False):
    """A token request. True if it may get tokens. stored and redirect_before were stored with the code."""
    if stored is None or verifier is None or not VERIFIER.fullmatch(verifier):
        return False
    if redirect_now is None:
        if not may_leave_out:
            return False
    elif redirect_now != redirect_before:  # Here the port counts too.
        return False
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode() == stored''')}
<p><code>authorize</code> and <code>redeem</code> are for the two requests, and <code>may_register</code> is for a new client. A wrong authorization request raises an error, so you cannot forget to look at the answer. The errors have two names, because the two cases need different answers. <code>redeem</code> returns True or False.</p>
<p>The functions want a <code>redirect_uri</code> in every authorization request. The RFC lets a client leave it out if it has registered only one. If you allow that, take the registered one yourself, before you call <code>authorize</code>.</p>
<p>A URI that RFC 3986 allows can still be refused here. Capital letters in the host, <code>/../</code> in the path and an <code>@</code> anywhere are refused, because programs read them in different ways. Write <code>%40</code> for an <code>@</code> in a path.</p>

<h2>The same in Node.js</h2>
<p>This needs Node.js 18 or newer and no packages. Save it as <code>oauth_checks.mjs</code>:</p>
{code(r'''// oauth_checks.mjs: what an authorization server checks on redirect URIs and PKCE.
import { createHash } from "node:crypto";
import { isIPv4, isIPv6 } from "node:net";

const WEB = new RegExp(
  "^(https?)://" +
  "(\\[[0-9A-Fa-f:.]+\\]|[a-z0-9.-]+)" + // The host. Capital letters would be a second way to write it.
  "(?::([1-9][0-9]{0,4}))?" + // The port.
  "(/[A-Za-z0-9._~!$&'()*+,;=:/%-]*)?" + // The path. There is no "@" and no "\" in it.
  "(?:\\?[A-Za-z0-9._~!$&()*+,;=:/?%-]*)?$"); // The query. A "#" is allowed nowhere.
const APP = /^[a-z][a-z0-9-]*\.[a-z0-9.-]*:\/(?!\/)[A-Za-z0-9._~!$&'()*+,;=:/?%-]*$/;
const BAD_PERCENT = /%(?![0-9A-Fa-f]{2})/;
const DOTS = /\/(\.|%2[Ee]){1,2}(\/|$)/; // Such as /../, which browsers take out.
const LABEL = /^(?!-)[a-z0-9-]{1,63}(?<!-)$/;
const NUMBER = /^([0-9]+|0x[0-9a-f]*)$/; // Browsers read a name that ends in a number as an address.
const HOME = ["127.0.0.1", "[::1]", "localhost"];
const HOME_PORT = /^(http:\/\/127\.0\.0\.1|http:\/\/\[::1\]):[0-9]+/; // Not localhost.
const VERIFIER = /^[A-Za-z0-9._~-]{43,128}$/;
const CHALLENGE = /^[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]$/; // The base64url text of 32 bytes.

// Show an error to the person. Never send them to this redirect URI.
export class ShowError extends Error {}
// The redirect URI is right, and PKCE is not. Redirect there with error=invalid_request.
export class TellClient extends Error {}

function goodHost(host) {
  if (host.startsWith("[")) return isIPv6(host.slice(1, -1));
  if (isIPv4(host)) return true;
  const labels = host.split(".");
  return host.length <= 253 && labels.every((label) => LABEL.test(label)) && !NUMBER.test(labels.at(-1));
}

// "https", "loopback" or "private", or null if nobody may register this text.
export function redirectKind(uri) {
  if (typeof uri !== "string" || BAD_PERCENT.test(uri)) return null;
  if (APP.test(uri)) return "private";
  const found = WEB.exec(uri);
  if (!found) return null;
  const [, scheme, host, port = "1", path = ""] = found;
  if (Number(port) > 65535 || DOTS.test(path)) return null;
  if (scheme === "http") return HOME.includes(host) ? "loopback" : null;
  return goodHost(host) ? "https" : null;
}

// native: you know that this client is an app on a phone or a computer.
export function mayRegister(native, uri) {
  const kind = redirectKind(uri);
  return kind === "https" || (native === true && kind !== null);
}

// The same text, or the same but for the port if the host is 127.0.0.1 or [::1].
export function redirectAllowed(registered, asked) {
  if (redirectKind(asked) === null) return false;
  const text = asked.replace(HOME_PORT, "$1");
  return registered.some((entry) => redirectKind(entry) !== null && entry.replace(HOME_PORT, "$1") === text);
}

// An authorization request. Returns what to store with the code. undefined stands for a parameter that is missing.
export function authorize(registered, redirectUri, challenge, method) {
  if (!redirectAllowed(registered, redirectUri)) throw new ShowError("wrong redirect_uri");
  if (typeof challenge !== "string" || method !== "S256" || !CHALLENGE.test(challenge)) throw new TellClient("wrong PKCE");
  return challenge;
}

// A token request. True if it may get tokens. stored and redirectBefore were stored with the code.
export function redeem(stored, verifier, redirectBefore, redirectNow, mayLeaveOut = false) {
  if (typeof stored !== "string" || typeof verifier !== "string" || !VERIFIER.test(verifier)) return false;
  if (redirectNow === undefined || redirectNow === null) {
    if (mayLeaveOut !== true) return false;
  } else if (redirectNow !== redirectBefore) { // Here the port counts too.
    return false;
  }
  return createHash("sha256").update(verifier).digest("base64url") === stored;
}''')}
<p>The functions look at the type of each value, because some web frameworks make a list out of a parameter that is there twice. To see them work, save this as <code>try.mjs</code> and run <code>node try.mjs</code>:</p>
{code(r'''import { ShowError, TellClient, authorize, mayRegister, redeem } from "./oauth_checks.mjs";

const registered = ["https://good.example/cb", "http://127.0.0.1/cb"];
const challenge = "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"; // From RFC 7636, appendix B.
const verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk";

function answer(uri, method) {
  try {
    return `store ${authorize(registered, uri, challenge, method)}`;
  } catch (why) {
    if (why instanceof ShowError) return "show an error, no redirect";
    if (why instanceof TellClient) return "redirect with error=invalid_request";
    throw why;
  }
}

console.log(mayRegister(false, "https://good.example/cb"), mayRegister(false, "http://127.0.0.1/cb"));
console.log(answer("http://127.0.0.1:51004/cb", "S256"));
console.log(answer("https://good.example.evil.example/cb", "S256"));
console.log(answer("https://good.example/cb", "plain"));
console.log(redeem(challenge, verifier, registered[0], registered[0]), redeem(challenge, undefined, registered[0], registered[0]));''')}
<p>It prints:</p>
{code(r'''true false
store E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
show an error, no redirect
redirect with error=invalid_request
true false''')}

<h2>What did we test?</h2>
<p>Both programs decide like the three functions of our library's starter below. We compared them with the model in <a href="{CORE}/blob/v0.25.0/codeflow/tests/reference.py">the library's tests</a> on 300,000 generated requests, of which 255,561 were different ones. They were registrations, authorization requests and token requests. There was no difference, with Python 3.9.6, 3.12.14 and 3.15.3 and with Node.js 18.20.8, 20.20.2, 22.24.0, 24.20.0 and 24.24.0. This is a test and not a proof.</p>
<p>We ran the small server in the next part with the same three versions of Python, and the script <code>probe.py</code> against it. We tried it with no other OAuth server.</p>

<h2>Where do the checks go?</h2>
<p>This small server shows it. It signs nobody in and gives a code to everyone, so use it only to try things. It listens only on your own computer. Save it as <code>login_server.py</code> beside <code>oauth_checks.py</code>, and start it with <code>python3 login_server.py 8090</code>:</p>
{code(r'''"""login_server.py PORT: shows where the checks go. It signs nobody in, so use it only for tests."""
import json
import secrets
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlencode, urlsplit

from oauth_checks import ShowError, TellClient, authorize, may_register, redeem

CLIENTS = {  # client_id: is it a native app, and its redirect URIs.
    "web": (False, ["https://good.example/cb"]),
    "tool": (True, ["http://127.0.0.1/cb"]),
}
CODES = {}
for native, uris in CLIENTS.values():
    assert all(may_register(native, uri) for uri in uris)


def read(text):
    """The parameters. One without a value counts as missing. None if one is there twice."""
    pairs = parse_qsl(text, keep_blank_values=True)
    names = [name for name, _ in pairs]
    return {name: value for name, value in pairs if value} if len(names) == len(set(names)) else None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        asked = read(url.query)
        if url.path != "/authorize" or not asked or asked.get("client_id") not in CLIENTS:
            return self.answer(400, {"error": "wrong request"})
        client, redirect_uri = asked["client_id"], asked.get("redirect_uri")
        try:
            challenge = authorize(CLIENTS[client][1], redirect_uri, asked.get("code_challenge"), asked.get("code_challenge_method"))
            # Here the person signs in and agrees.
            code = secrets.token_urlsafe(32)
            CODES[code] = (client, redirect_uri, challenge, time.monotonic() + 60)
            result = {"code": code}
        except ShowError:
            return self.answer(400, {"error": "wrong redirect_uri"})  # No redirect.
        except TellClient:
            result = {"error": "invalid_request", "error_description": "PKCE with S256 is required"}
        if "state" in asked:
            result["state"] = asked["state"]
        self.send_response(303)
        self.send_header("Location", redirect_uri + ("&" if "?" in redirect_uri else "?") + urlencode(result))
        self.end_headers()

    def do_POST(self):
        size = self.headers.get("Content-Length", "")
        asked = read(self.rfile.read(int(size)).decode("latin-1")) if size.isdecimal() and int(size) < 10000 else None
        if self.path != "/token" or not asked or asked.get("grant_type") != "authorization_code":
            return self.answer(400, {"error": "invalid_request"})
        # pop takes the code out in one step, so it works only once, also if this request is wrong.
        client, redirect_uri, challenge, end = CODES.pop(asked.get("code"), (None, None, None, 0))
        # Both must be right. A client with a secret has to prove here that it is this client.
        right = client is not None and client == asked.get("client_id") and time.monotonic() < end
        if not right or not redeem(challenge, asked.get("code_verifier"), redirect_uri, asked.get("redirect_uri")):
            return self.answer(400, {"error": "invalid_grant"})
        self.answer(200, {"access_token": secrets.token_urlsafe(32), "token_type": "Bearer"})

    def answer(self, status, value):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(value).encode() + b"\n")


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()''')}
<p>In a second terminal, ask for a code and then for a token. The secret and its hash are those of <a href="https://www.rfc-editor.org/rfc/rfc7636#appendix-B">RFC 7636, appendix B</a>:</p>
{code(r'''code=$(curl -s -o /dev/null -w '%{redirect_url}' -G http://127.0.0.1:8090/authorize \
  -d response_type=code -d client_id=web --data-urlencode redirect_uri=https://good.example/cb \
  -d code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM -d code_challenge_method=S256 | sed 's/.*code=//')

curl -s http://127.0.0.1:8090/token -d grant_type=authorization_code -d client_id=web -d "code=$code" \
  --data-urlencode redirect_uri=https://good.example/cb -d code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk''')}
<p>This prints a token. Run the last command again, and it prints <code>{{"error": "invalid_grant"}}</code>, because the code is used up.</p>

<h2>What else does the server have to do?</h2>
<p>The functions see one request and remember nothing. These things are up to you:</p>
<ul>
  <li><strong>Each code works once.</strong> Look it up and take it out in one step, so that two requests at the same time cannot both have it. If it comes again, refuse it, and revoke the tokens that came from it if you can (<a href="https://www.rfc-editor.org/rfc/rfc6749#section-4.1.2">RFC 6749, 4.1.2</a>).</li>
  <li><strong>A code ends soon.</strong> RFC 6749 recommends 10 minutes at most. Our small server takes one minute.</li>
  <li><strong>A code belongs to one client.</strong> Store the client with the code, and refuse every other one. Both checks must pass, this one and the time. Pocket ID refused only if both were wrong (<a href="https://github.com/advisories/GHSA-qh6q-598w-w6m2">CVE-2026-28513</a>, fixed in 2.4.0).</li>
  <li><strong>Ask a client for its secret or key</strong> if it has one. PKCE does not replace this. With DPoP, the tokens can be tied to a key of the client, and <a href="../check-a-dpop-proof-on-your-server/">another guide</a> shows the checks.</li>
  <li><strong>Send <code>state</code> back unchanged</strong>, also with an error. The client compares it. Authorization servers for MCP should also send <a href="https://www.rfc-editor.org/rfc/rfc9207"><code>iss</code></a>, their own name, so that a client that knows several servers does not mix them up. <a href="../find-the-authorization-server-of-an-mcp-server/">Another guide</a> shows what the client does with it.</li>
  <li><strong>Say that you support PKCE.</strong> Put <code>"code_challenge_methods_supported": ["S256"]</code> into your metadata. MCP clients <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#authorization-code-protection">must refuse to go on</a> without it.</li>
  <li><strong>Parameters.</strong> One without a value counts as missing, and none may be there twice (<a href="https://www.rfc-editor.org/rfc/rfc6749#section-3.1">RFC 6749, 3.1</a>).</li>
  <li><strong>Redirect with status 303</strong> after the login form, and never with 307. With 307, the browser sends the password on to the client (<a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.12">RFC 9700, 4.12</a>).</li>
</ul>

<h3>Clients that register themselves</h3>
<p>With dynamic registration, or with a metadata document at the address of the client, as MCP has it, anybody can be a client. Then the redirect URI can be right and still belong to an attacker. That a client calls itself native proves nothing either.</p>
<ul>
  <li><strong>Let the person sign in first</strong>, and redirect without a question only to clients that you trust. This is also true for errors and for the button "Deny" (<a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.11.2">RFC 9700, 4.11.2</a>). In n8n, "Deny" led to any address that a stranger had registered (<a href="https://github.com/advisories/GHSA-f6x8-65q6-j9m9">CVE-2026-42230</a>, fixed in 1.123.32, 2.17.4 and 2.18.1).</li>
  <li><strong>Show the host of the redirect URI</strong> on the page where the person agrees. For metadata documents, MCP <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#localhost-redirect-uri-risks">demands this</a>, and it recommends a warning if there are only <code>localhost</code> addresses.</li>
  <li><strong>Ask again for each client</strong> if your server passes the login on to another provider with one fixed client id. That provider knows only you, and may not ask the person a second time. MCP <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#confused-deputy-problem">demands this</a> too.</li>
  <li><strong>Fetch a metadata document with care.</strong> The address comes from a stranger. <a href="../fetch-a-user-url-without-ssrf/">Another guide</a> shows how.</li>
</ul>

<h2>Is redirect_uri still in the token request?</h2>
<p>In OAuth 2.0 yes, and in OAuth 2.1 no. RFC 6749 <a href="https://www.rfc-editor.org/rfc/rfc6749#section-4.1.3">demands it</a> if it was in the authorization request, and both must be identical. Here the port counts too, so do not use the function with the exception.</p>
<p>The draft of OAuth 2.1 <a href="https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-10.2">has taken it out</a>, because PKCE does the work. A client that follows only this draft does not send it. MCP builds on the draft, so you can meet such clients there. A server for both must accept the parameter and check it as before.</p>
<p>So: if it is there, compare it. If it is missing, refuse, except for clients that you know to follow OAuth 2.1. For these, set <code>may_leave_out</code>. This is safe only because the functions always demand PKCE.</p>

<h2>Test your own server</h2>
<p>Save this as <code>probe.py</code>. It sends authorization requests to your server, prints the status and where the answer leads, and follows nothing:</p>
{code(r'''"""probe.py AUTHORIZE_URL CLIENT_ID REDIRECT_URI: sends wrong requests to your own server and follows nothing."""
import http.client
import sys
from urllib.parse import urlencode, urlsplit

server, client, right = sys.argv[1:]
url, home = urlsplit(server), urlsplit(right)
host, rest = home.netloc, home.path
S256 = {"code_challenge": "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM", "code_challenge_method": "S256"}


def ask(what, *uris, **pkce):
    query = [("response_type", "code"), ("client_id", client), ("state", "s1"), *(("redirect_uri", uri) for uri in uris), *pkce.items()]
    kind = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    line = kind(url.netloc, timeout=10)
    line.request("GET", (url.path or "/") + "?" + urlencode(query))
    answer = line.getresponse()
    print(f"{answer.status} {(answer.getheader('Location') or 'no redirect')[:60]:60} {what}")


print("Right. It may lead to your login page, or back to the client with a code:")
ask("the registered URI", right, **S256)
print("Wrong redirect URI. Nothing may lead to the client or to evil.example:")
ask("another host", f"https://evil.example{rest}", **S256)
ask("a host that starts like yours", f"https://{host}.evil.example{rest}", **S256)
ask("your host as user info", f"https://{host}@evil.example{rest}", **S256)
ask("your host in the path", f"https://evil.example/.{host}{rest}", **S256)
ask("a subdomain", f"https://x.{host}{rest}", **S256)
ask("http in place of https", f"http://{host}{rest}", **S256)
ask("another port", f"https://{host}:444{rest}", **S256)
ask("more behind the path", f"{right}/x", **S256)
ask("a way out of the path", f"{right}/../x", **S256)
ask("one more parameter", f"{right}?next=https://evil.example", **S256)
ask("a fragment", f"{right}#x", **S256)
ask("this computer", "http://127.0.0.1:8000/cb", **S256)
ask("two redirect URIs", right, "https://evil.example/cb", **S256)
ask("wrong redirect URI and no PKCE", "https://evil.example/cb")
print("Wrong PKCE. Each one should lead to the client with error=invalid_request:")
ask("no challenge", right)
ask("the method plain", right, code_challenge=S256["code_challenge"], code_challenge_method="plain")
ask("no method, which means plain", right, code_challenge=S256["code_challenge"])
ask("a challenge that is too short", right, code_challenge="abc", code_challenge_method="S256")''')}
<p>Give it your authorization endpoint, a client and an https redirect URI of this client without a query. Use it only for a server of your own. For the small server above:</p>
{code(r'''python3 probe.py http://127.0.0.1:8090/authorize web https://good.example/cb''')}
<p>It prints this, with another code:</p>
{code(r'''Right. It may lead to your login page, or back to the client with a code:
303 https://good.example/cb?code=FvfSzh_4HP2X-Y0tLFHIsQZFswILbxC the registered URI
Wrong redirect URI. Nothing may lead to the client or to evil.example:
400 no redirect                                                  another host
400 no redirect                                                  a host that starts like yours
400 no redirect                                                  your host as user info
400 no redirect                                                  your host in the path
400 no redirect                                                  a subdomain
400 no redirect                                                  http in place of https
400 no redirect                                                  another port
400 no redirect                                                  more behind the path
400 no redirect                                                  a way out of the path
400 no redirect                                                  one more parameter
400 no redirect                                                  a fragment
400 no redirect                                                  this computer
400 no redirect                                                  two redirect URIs
400 no redirect                                                  wrong redirect URI and no PKCE
Wrong PKCE. Each one should lead to the client with error=invalid_request:
303 https://good.example/cb?error=invalid_request&error_descript no challenge
303 https://good.example/cb?error=invalid_request&error_descript the method plain
303 https://good.example/cb?error=invalid_request&error_descript no method, which means plain
303 https://good.example/cb?error=invalid_request&error_descript a challenge that is too short''')}
<ul>
  <li><strong>A wrong redirect URI that shows up in the second column</strong> means that your server sends people there.</li>
  <li><strong>If every line leads to your login page</strong>, the script has not seen your check yet. Open the wrong addresses in a browser, sign in, and look where you end. It is better to check before the login.</li>
  <li><strong>"Two redirect URIs"</strong> must not lead to either of them, because programs differ in which one they take.</li>
</ul>
<p>For a client that has registered <code>http://127.0.0.1/cb</code>, ask for these redirect URIs too. Only the first may pass:</p>
{code(r'''http://127.0.0.1:51004/cb
http://127.0.0.1:51004/cb/
http://127.0.0.1:51004/cb?a=b
http://localhost:51004/cb
http://[::1]:51004/cb
http://127.0.0.2:51004/cb
http://127.0.0.1.evil.example:51004/cb
http://127.0.0.1:51004@evil.example/cb''')}
<p>Then try the token endpoint. Get a new code for each line. Only the first may give a token:</p>
<ol>
  <li>Everything right, as in the two commands above.</li>
  <li>The same code a second time.</li>
  <li>No <code>code_verifier</code>, and then one without a value.</li>
  <li>Another <code>code_verifier</code> of the right length.</li>
  <li>The <code>code_challenge</code> as <code>code_verifier</code>.</li>
  <li>The <code>client_id</code> of another client.</li>
  <li>Another <code>redirect_uri</code>. For a client on <code>127.0.0.1</code>, the same one with another port.</li>
  <li>No <code>redirect_uri</code>. This may pass only for clients that follow OAuth 2.1.</li>
  <li>A code that is older than your limit.</li>
  <li>If your server gives codes without PKCE: such a code, with a <code>code_verifier</code>.</li>
</ol>
<p>For a wrong code or a wrong verifier, the answer is status <code>400</code> with <code>invalid_grant</code>. We sent the first nine to the small server above, and only the first gave a token. It gives no code without PKCE, so the tenth cannot happen there.</p>

<h2>With a proved library in Rattle</h2>
<p><a href="https://github.com/anthropics/rattle">Rattle</a> is a language whose compiler checks proofs about your code. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <a href="{CORE}/tree/v0.25.0/codeflow">codeflow</a> is in Core from version 0.25.0. This is a whole program for the authorization request, <code>src/main.rt</code>:</p>
{code(r'''#![total]

use stack_codeflow::{Policy, check_request, redirect_allowed};

ghost { use Rattle.stack_codeflow.specs as codeflow };
ghost { from RattleOwnership.References use RefValue };

#[derive(Copy, Clone, PartialEq, Eq)]
pub enum Refused {
    /// Show an error to the person. Never send them to this URI.
    ShowError,
    /// The redirect URI is right, and PKCE is not. Send `invalid_request` to the client at this URI.
    TellClient,
}

/// An authorization request. Store what comes back with the code.
fn authorize<'a>(registered: &[&[u8]], redirect: &[u8], challenge: Option<&'a [u8]>, method: Option<&[u8]>) -> Result<&'a [u8], Refused>
    ensures checked {
        (stored : _) → result ≡ Ok stored
            → codeflow.Allowed registered.now redirect.now × codeflow.IsChallenge stored.now × (challenge ≡ Some stored)
                × ((name : RefValue (List ℕ)) × (method ≡ Some name) × (name.now ≡ [ 83, 50, 53, 54 ])) -- S256
    }
    ensures told { result ≡ Err types.TellClient → codeflow.Allowed registered.now redirect.now }
{
    if !redirect_allowed(registered, redirect) {
        return Err(Refused::ShowError);
    }
    match check_request(Policy::Required, challenge, method) {
        Ok(Some(stored)) => Ok(stored),
        Ok(None) => Err(Refused::TellClient),
        Err(_) => Err(Refused::TellClient),
    }
}

fn main() -> u8 {
    let registered: [&[u8]; 2] = [b"https://good.example/cb", b"http://127.0.0.1/cb"];
    let challenge: Option<&[u8]> = Some(b"E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM");
    let right = authorize(&registered, b"http://127.0.0.1:51004/cb", challenge, Some(b"S256")).is_ok();
    let stolen = authorize(&registered, b"https://good.example@evil.example/cb", challenge, Some(b"S256")).is_ok();
    let plain = authorize(&registered, b"https://good.example/cb", challenge, Some(b"plain")).is_ok();
    if right && !stolen && !plain { 0 } else { 1 }
}''')}
<p>The lines with <code>ensures</code> are the contract. The proof is short, because the library has done the work. This is <code>proofs/Lib.antt</code>:</p>
{code(r'''from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)''')}
<p>To start from a finished project with all three functions, <code>may_register</code>, <code>authorize</code> and <code>redeem</code>, run:</p>
{code(f'''{INSTALL}
rattle-stack setup login --with codeflow''')}

<h2>What the proof says</h2>
<p>For every list of entries and every request, and not only for the ones that we tried:</p>
<ul>
  <li><strong><code>checked</code>:</strong> if a challenge comes back, then the redirect URI is allowed by our <a href="{CORE}/blob/v0.25.0/codeflow/specs/Defs.antt">written definition</a>, which quotes the RFCs. The method is <code>S256</code>, and the challenge is the one of the request and has the right form.</li>
  <li><strong><code>told</code>:</strong> the answer <code>TellClient</code> comes only if the redirect URI is allowed. So whoever redirects only then never sends an error to a wrong place.</li>
  <li><strong>In the library itself</strong>, both directions are proved: what the definition allows passes, and nothing else does. What is let through differs from its entry in the port at most.</li>
</ul>
<p>We changed the program so that it answers <code>TellClient</code> for a wrong redirect URI, and the prover refused it at <code>told</code>. For the listing above, and for the project that <code>setup</code> makes, we ran the quick check of the proofs, which Rattle calls a trial, and it passed. We have not run a full build of this listing alone.</p>

<h2>What the proof does not say</h2>
<ul>
  <li><strong>Nothing about your server.</strong> Codes that work once, the time, the client, the login and the page for errors are up to you.</li>
  <li><strong>Nothing about security itself.</strong> That nobody finds the secret for a hash is an assumption about SHA-256 and about the random bytes of the client.</li>
  <li><strong>Nothing about timing.</strong></li>
  <li><strong>Nothing about the programs in Python and Node.js.</strong> They are tested against the model, and not proved.</li>
</ul>
<p>We attacked the library before its release, with 134 wrong programs and definitions. The prover refused 113. Of the 21 that it accepted, 12 were wrong definitions with code that agreed, and 1 passed an example whose contract said too little. These 13 are fixed. The other 8 were harmless. <a href="{CORE}/blob/v0.25.0/docs/contract-attacks/round-15.md">The report</a> also has the mistakes in our own advice: our first example gave one answer for a wrong redirect URI and for wrong PKCE. No independent review. Rattle is a research toolchain, and nobody has audited the library.</p>""",
    ),
    dict(
        slug="find-the-authorization-server-of-an-mcp-server",
        question="How does an MCP client find the right authorization server?",
        summary="How an MCP client gets from a 401 answer to the right login server and keeps tokens apart, with functions in Python and Node.js to copy and a local server to test your client.",
        answer=("Read <code>resource_metadata</code> in the 401 answer, or make the well-known URL yourself. Compare <code>resource</code> in that document with the URL that you asked for. Take the issuer from it, fetch the metadata of the issuer, and compare <code>issuer</code> too, each byte for byte. "
                "If a text differs, stop. Store access tokens under issuer and resource together, and client secrets and refresh tokens under the issuer. When the browser comes back, compare <code>iss</code> before you send the code anywhere. "
                "Below are functions in Python and Node.js, a server with mistakes to test your client, and a proved library for Rattle."),
        body=f"""<h2>What can go wrong?</h2>
<p>An MCP server does not sign people in. It names another server that does, the authorization server. Your client has never seen either of them, and it has to believe what the MCP server says. So a bad MCP server can try to lead your client to a wrong place, or to get something that belongs to another server.</p>
<p>All of these were found in real clients. Each one is public and fixed, and we read each one on 2 January 2027.</p>
<ul>
  <li><strong>Secrets go to an authorization server that the MCP server picked.</strong> The client had a client secret or a refresh token from one authorization server, and sent it to another one. This was so in the MCP SDKs for TypeScript (<a href="https://github.com/advisories/GHSA-6qxp-vccf-f47h">CVE-2026-104850</a>, fixed in 1.31.0, and in 2.2.0 of the new client package) and Python (<a href="https://github.com/advisories/GHSA-qx49-fqc8-xw99">CVE-2026-115563</a>, fixed in 1.30.0 and 2.2.0). For some uses the new version is not enough. If you give these SDKs a client secret of your own, you must also tell them its issuer. Both advisories say how.</li>
  <li><strong>A refresh token goes to the MCP server.</strong> After a restart, FastMCP did not know the token endpoint yet, and asked at <code>/token</code> on the MCP server (<a href="https://github.com/PrefectHQ/fastmcp/security/advisories/GHSA-7mhg-vrpr-rxvq">GHSA-7mhg-vrpr-rxvq</a>, fixed in 3.4.17 and 4.2.11). The fix missed old tokens that were stored without an issuer (<a href="https://github.com/PrefectHQ/fastmcp/security/advisories/GHSA-fv6q-rxqh-729h">GHSA-fv6q-rxqh-729h</a>, fixed in 3.4.18 and 4.2.12).</li>
  <li><strong>Nobody compares <code>resource</code>.</strong> A bad server copies the metadata of a good one. The person signs in for the good server, and the client sends the token to the bad one. This was so in the MCP SDK for Rust (<a href="https://github.com/advisories/GHSA-33f5-2c5q-wgwj">CVE-2026-63127</a>, fixed in 2.0.0).</li>
  <li><strong>The client fetches any URL.</strong> The Rust SDK also fetched each address in the 401 answer, such as one inside your own network (<a href="https://github.com/advisories/GHSA-c9xm-49cp-xcr9">GHSA-c9xm-49cp-xcr9</a>, fixed in 2.0.0). Later it looked only at the text of the host. A name that leads to an inside address still passed (<a href="https://github.com/modelcontextprotocol/rust-sdk/security/advisories/GHSA-5p52-q7pq-9fq2">GHSA-5p52-q7pq-9fq2</a>, fixed in 3.7.0).</li>
  <li><strong>The client follows redirects.</strong> With status 307 or 308, the next host gets the whole request again. In the TypeScript SDK, this could be a token request with the refresh token and the client secret (<a href="https://github.com/modelcontextprotocol/typescript-sdk/security/advisories/GHSA-6prh-2h8m-c8cw">CVE-2026-111769</a>, fixed in 1.32.0, and in 2.3.0 of the client package). The Python SDK followed them too (<a href="https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-5h93-6whr-6q8j">CVE-2026-116685</a>, fixed in 1.30.0 and 2.2.0).</li>
  <li><strong>The login address runs a command.</strong> The client opens <code>authorization_endpoint</code> in a browser, and the other side wrote this text. In mcp-remote it could run commands on your computer (<a href="https://github.com/advisories/GHSA-6xpm-ggf7-wc3p">CVE-2025-6514</a>, fixed in 0.1.16). In FastMCP for TypeScript the URL went through <code>cmd /c start</code> on Windows (<a href="https://github.com/PrefectHQ/fastmcp/security/advisories/GHSA-55mv-72ff-88r2">GHSA-55mv-72ff-88r2</a>, fixed in 1.19.0).</li>
</ul>

<h2>Which key do I store a token under?</h2>
<p>This is the mistake that matters most, and no check of a document finds it. Look at this case:</p>
<ol>
  <li>Your client is signed in at <code>https://files.example/mcp</code>. The token came from <code>https://login.example</code>.</li>
  <li>The person adds another MCP server, <code>https://evil.example/mcp</code>. Its metadata names <code>https://login.example</code> too. Any server may do that, and it tells no lie about its own address. So every check passes.</li>
  <li>Your client looks for a token from <code>https://login.example</code>. It finds one, and sends it to <code>https://evil.example/mcp</code>.</li>
</ol>
<p>Now the bad server has the token for the files. The MCP specification says that a client must not send a token that came from <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization#token-handling">another authorization server</a>. Here it is the same one, so this rule alone does not help. Use these keys:</p>
<ul>
  <li><strong>Access token: issuer and resource together.</strong> The issuer is the name of the authorization server, and the resource is the URL of the MCP server. Send the token only to this resource.</li>
  <li><strong>Refresh token: issuer.</strong> Send it only to the token endpoint of this issuer.</li>
  <li><strong>Client ID and client secret: issuer.</strong> MCP <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration#authorization-server-binding">demands this</a>. If an MCP server names another issuer than before, register again there, or show an error. Only a client ID that is the URL of a <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration#client-id-metadata-documents">metadata document</a> is good everywhere.</li>
  <li><strong>If your program serves several people</strong>, the person is a part of each key too.</li>
</ul>
<p>An old entry without an issuer fits nothing. Delete it and sign in again. Do not write the next issuer that you see beside it.</p>
<p>We found no public advisory about access tokens that are looked up by issuer alone. But we made this mistake ourselves: a draft of the README of our library gave that advice. We found it before the release.</p>
<p>Also send <code>resource</code> with the full URL of the MCP server, in the authorization request and in the token request (<a href="https://www.rfc-editor.org/rfc/rfc8707#section-2">RFC 8707</a>). Then the authorization server can make a token that is good only there. It helps only if the authorization server looks at it, and you cannot see that from outside. So show the person the scopes that you ask for. And have no secret in that URL, such as <code>?api_key=</code>, because the authorization server gets it.</p>
<p>A token that is tied to a key is of no use to the wrong server. <a href="../check-a-dpop-proof-on-your-server/">Another guide</a> shows how a server checks that.</p>

<h2>The way from the 401 to the token</h2>
<p>These steps follow the <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/authorization-server-discovery">MCP specification of 28 July 2026</a>. The functions below do the checks.</p>
<ol>
  <li><strong>Send your request without a token.</strong> The answer is <code>401</code>. Its header <code>WWW-Authenticate</code> can have the parameters <code>resource_metadata</code> and <code>scope</code>. Read only those of the scheme <code>Bearer</code>. If the header is missing or broken, go on without it.</li>
  <li><strong>Fetch the metadata of the resource.</strong> Use the URL from the header. If there is none, make it yourself: put <code>/.well-known/oauth-protected-resource</code> between the host and the path, and then try it without the path.</li>
  <li><strong>Compare <code>resource</code></strong> in this document with the URL of your request, byte for byte. If you made the URL without the path, compare with the address without the path. If they differ, use nothing of the document (<a href="https://www.rfc-editor.org/rfc/rfc9728#section-3.3">RFC 9728, 3.3</a>).</li>
  <li><strong>Take an issuer</strong> from <code>authorization_servers</code>. It is an https URL without a query and a fragment. If there are several, you choose.</li>
  <li><strong>Fetch the metadata of the authorization server.</strong> You make two or three URLs from the issuer, see below.</li>
  <li><strong>Compare <code>issuer</code></strong> in this document with the issuer from step 4, byte for byte (<a href="https://www.rfc-editor.org/rfc/rfc8414#section-3.3">RFC 8414, 3.3</a>). Do not take the issuer from the document itself, because then you compare it with itself.</li>
  <li><strong>Look for <code>S256</code></strong> in <code>code_challenge_methods_supported</code>. If the member is missing, MCP says that a client <a href="https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#authorization-code-protection">must refuse to go on</a>.</li>
  <li><strong>Check the endpoints.</strong> Each has to be an https URL. It may have another host than the issuer.</li>
  <li><strong>Show the person two hosts</strong>, that of the issuer and that of the login page. Show them again if one has changed. All checks so far pass for a bad server that is honest about its own name.</li>
  <li><strong>Store what you need later</strong>, and open the browser.</li>
  <li><strong>Check the answer:</strong> first <code>state</code>, then <code>iss</code>. Only then send the code to the token endpoint that you stored.</li>
  <li><strong>Store the token</strong> under issuer and resource, and send your request again.</li>
</ol>
<p>Later the server can answer <code>403</code> and ask for more scopes. Then go the same way, with the same checks.</p>

<h3>Which URLs do I try?</h3>
<p>For the resource <code>https://mcp.example.com/mcp</code>:</p>
{code(r'''https://mcp.example.com/.well-known/oauth-protected-resource/mcp
https://mcp.example.com/.well-known/oauth-protected-resource''')}
<p>For the issuer <code>https://auth.example.com/tenant1</code>, in this order:</p>
{code(r'''https://auth.example.com/.well-known/oauth-authorization-server/tenant1
https://auth.example.com/.well-known/openid-configuration/tenant1
https://auth.example.com/tenant1/.well-known/openid-configuration''')}
<p>The last one is the form of <a href="https://openid.net/specs/openid-connect-discovery-1_0.html#ProviderConfigurationRequest">OpenID Connect Discovery</a>, which puts the text at the end. Without a path, the second and the third are the same, so there are two. One slash at the end of an issuer goes away when you make the URL. In the comparison it stays.</p>

<h3>When do I go on to the next URL, and when do I stop?</h3>
<ul>
  <li><strong>It is a document</strong> if the status is <code>200</code> and the type is <code>application/json</code>. Take it, and try no other URL. If a check refuses it, stop.</li>
  <li><strong>Go on</strong> if the status is from <code>400</code> to <code>499</code>, or if it is <code>200</code> with another type. Some servers send an HTML page for every path.</li>
  <li><strong>Stop</strong> in all other cases: no answer, a wrong certificate, a redirect, a status from <code>500</code>. Try again later. Else somebody who can disturb one request decides which document you read.</li>
</ul>
<p>The RFCs give the order, and RFC 8414 says to fall back if the first request <a href="https://www.rfc-editor.org/rfc/rfc8414#section-5">fails</a>. They do not say exactly what that means. These rules are our advice.</p>

<h3>What do I fetch with?</h3>
<ul>
  <li><strong>Follow no redirect</strong>, neither for a document nor for a request with a token, a code or a secret. In Node.js, give <code>fetch</code> the option <code>redirect: "manual"</code>. In Python, <code>http.client</code> follows none, and <code>urllib.request</code> does.</li>
  <li><strong>Keep away from your own network.</strong> All these URLs come from strangers, and a name can lead to any address. Look at the address when you connect. <a href="../fetch-a-user-url-without-ssrf/">Another guide</a> shows how. This is also true for the token endpoint and the registration endpoint.</li>
  <li><strong>Fetch <code>resource_metadata</code> only from the origin that you asked.</strong> RFC 9728 allows any URL there. This limit is our choice. The well-known URLs still work without the hint.</li>
  <li><strong>Limit the size and the time</strong>, and check the certificate.</li>
  <li><strong>Never give a URL to a shell.</strong> <code>&amp;</code>, <code>$</code>, <code>;</code> and <code>(</code> may stand in a good URL. Start the browser with the URL as one argument, without <code>sh -c</code> and without <code>cmd /c</code>.</li>
</ul>

<h2>What do I store with state?</h2>
<p><code>state</code> is a random text that you send along, and the response brings it back. Before you open the browser, store these things under it:</p>
<ul>
  <li>the issuer, and whether its metadata promises <code>iss</code></li>
  <li>the token endpoint</li>
  <li>the client ID and the redirect URI</li>
  <li>the PKCE secret, which is called <code>code_verifier</code></li>
  <li>the resource</li>
</ul>
<p>When the response comes, find the entry by its <code>state</code> and take it out, so that it works once. If you do not know the <code>state</code>, refuse. In a web application, the entry must also belong to the browser that started the login. Do not fetch the metadata again at this point. The answer could be another one now.</p>

<h2>What does iss protect against?</h2>
<p>It stops the mix-up attack (<a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.4">RFC 9700, 4.4</a>). The person starts a login at a bad authorization server. That one sends the browser on to a good one, where the person agrees. The good one sends a real code back to your client. Your client thinks that it came from the bad server, and sends the code there. PKCE does not stop this, because your client sends the <code>code_verifier</code> to the same wrong place.</p>
<p>With <a href="https://www.rfc-editor.org/rfc/rfc9207">RFC 9207</a>, the response has the issuer in the parameter <code>iss</code>. Decode the form once, and compare byte for byte with the issuer that you stored:</p>
<ul>
  <li><strong>It is the same:</strong> go on.</li>
  <li><strong>It differs:</strong> refuse, <strong>also if the metadata promised nothing</strong>. A check that runs only after a promise is a common way to get this wrong.</li>
  <li><strong>It is there twice:</strong> refuse.</li>
  <li><strong>It is missing, and was promised:</strong> refuse. The promise is <code>"authorization_response_iss_parameter_supported": true</code> in the metadata.</li>
  <li><strong>It is missing, and was not promised:</strong> see the next part.</li>
</ul>
<p>Do all of this for a response with an error too. If you refuse, do not show its <code>error_description</code>. An attacker can have written it.</p>

<h3>And if a server sends none?</h3>
<p>This is common. Of 25 well-known servers whose metadata we read on 2 January 2027, 14 did not promise it. MCP lets you go on then. But nothing has checked where the response came from.</p>
<p>RFC 9700 has one more defence: a different redirect URI for each issuer. Your client then sees at which one the response came in. <a href="https://www.rfc-editor.org/rfc/rfc9700#section-4.4.2.2">The same RFC</a> says how an attacker can get around it: they register a client of their own at the good server, with the redirect URI that you gave to the bad one. So it does not help where everybody can register. It does not help either if one client metadata document lists all your redirect URIs.</p>
<p>What is left is a choice: refuse such servers, or go on only with those that the person or you put on a list. If your client only ever uses one authorization server, this attack does not exist.</p>

<h2>Functions in Python</h2>
<p>This needs Python 3.9.5 or newer, and only its own library. It fetches nothing. Save it as <code>mcp_discovery.py</code>:</p>
{code(r'''"""mcp_discovery.py: the checks between a 401 answer and the login. It fetches nothing."""
import ipaddress
import json
import re

LONGEST = 2000  # Bytes of a URL in a document.
CHARS = r"[A-Za-z0-9._~!$&()*+,;=:/-]|%[0-9A-Fa-f]{2}"
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
URL = re.compile(rf"(https://(\[[0-9A-Fa-f:.]+\]|{LABEL}(?:\.{LABEL})*)(?::([1-9][0-9]{{0,4}}))?)((?:/(?:{CHARS}|')*)?)((?:\?(?:{CHARS}|\?)*)?)")
DOTS = re.compile(r"/(?:\.|%2[eE]){1,2}(?:/|\Z)")
TOKEN = r"[!#$%&'*+.^_`|~0-9A-Za-z-]+"
PARAM = rf'({TOKEN})[ \t]*=[ \t]*({TOKEN}|"(?:[\t !#-\[\]-~\x80-\xff]|\\[\t -~\x80-\xff])*")'
CHALLENGE = re.compile(rf"({TOKEN})(?: +(?:{PARAM}|[A-Za-z0-9._~+/-]+=*))?")
QUOTED_OR_COMMA = re.compile(r'"(?:[^"\\]|\\.)*"?|,', re.DOTALL)
SCOPE = re.compile(r"[!#-\[\]-~]+(?: [!#-\[\]-~]+)*")
IP_LIKE = re.compile(r"(?:.*\.)?(?:[0-9]+|0x[0-9a-f]*)")


class Refused(Exception):
    """The text is the reason."""


def good_host(host):
    try:
        if host[0] == "[":
            return bool(ipaddress.IPv6Address(host[1:-1]))
        return bool(ipaddress.IPv4Address(host))
    except ValueError:
        return host[0] != "[" and len(host) <= 253 and not IP_LIKE.fullmatch(host)


def split(text, query_allowed=True):
    """The origin, the path and the query of an https URL without a fragment, or None."""
    found = URL.fullmatch(text) if isinstance(text, str) else None
    if not found or int(found[3] or 1) > 65535 or DOTS.search(found[4]) or not good_host(found[2]):
        return None
    return (found[1], found[4], found[5]) if query_allowed or not found[5] else None


# The challenge.

def challenges(lines):
    """The scheme and the parameters of each challenge, from the values of all WWW-Authenticate lines."""
    found = []
    for line in lines:
        cuts = [match.start() for match in QUOTED_OR_COMMA.finditer(line) if match[0] == ","]
        for start, end in zip([0, *(cut + 1 for cut in cuts)], [*cuts, len(line)]):
            piece = line[start:end].strip(" \t")
            if not piece:
                continue
            param = re.fullmatch(PARAM, piece)
            name, value = param.groups() if param else (None, None)
            if not param:
                begun = CHALLENGE.fullmatch(piece)
                if not begun:
                    raise Refused("Malformed")
                scheme, name, value = begun.groups()
                found.append((scheme.lower(), []))
            if name:
                if not found:
                    raise Refused("Malformed")
                found[-1][1].append((name.lower(), value[1:-1] if value[0] == '"' else value))
    return found


def read_challenge(lines, asked, same_origin=True):
    """resource_metadata and scope of the one Bearer challenge. Each may be None. asked is the URL of your request."""
    if not split(asked):
        raise Refused("Asked")
    bearers = [params for scheme, params in challenges(lines) if scheme == "bearer"]
    if len(bearers) != 1:
        raise Refused("ManyBearers" if bearers else "NoBearer")
    urls, scopes = ([value for name, value in bearers[0] if name == wanted] for wanted in ("resource_metadata", "scope"))
    if len(urls) > 1 or len(scopes) > 1:
        raise Refused("Repeated")
    if any("\\" in value for value in urls + scopes):
        raise Refused("Escape")
    if scopes and not SCOPE.fullmatch(scopes[0]):
        raise Refused("Scope")
    if urls and not split(urls[0]):
        raise Refused("Metadata")
    if urls and same_origin and split(urls[0])[0] != split(asked)[0]:
        raise Refused("OtherOrigin")
    return (urls or [None])[0], (scopes or [None])[0]


# The well-known URLs.

def resource_metadata_url(resource):
    parts = split(resource)
    if not parts:
        raise Refused("Identifier")
    origin, path, query = parts
    return f"{origin}/.well-known/oauth-protected-resource{'' if path == '/' else path}{query}"


def server_metadata_urls(issuer):
    """In the order in which to ask."""
    parts = split(issuer, query_allowed=False)
    if not parts:
        raise Refused("Identifier")
    origin, path, _ = parts
    path = path[:-1] if path.endswith("/") else path
    urls = [f"{origin}/.well-known/oauth-authorization-server{path}", f"{origin}/.well-known/openid-configuration{path}"]
    return urls + [f"{origin}{path}/.well-known/openid-configuration"] if path else urls


# The documents. They come as bytes.

class Members(list):
    """The names and values of an object. A dict would hide a name that is there twice."""

    def only(self, name):
        found = [value for key, value in self if key == name]
        return found[0] if len(found) == 1 else None


def no_constant(text):
    raise ValueError(text)  # NaN and Infinity are no JSON.


def depth(value):
    inner = [item for _, item in value] if isinstance(value, Members) else value
    return 1 + max(map(depth, inner), default=0) if isinstance(inner, list) else 0


def read_object(document, reason):
    try:
        value = json.loads(document.decode("utf-8"), object_pairs_hook=Members, parse_constant=no_constant, parse_int=float)
        if isinstance(value, Members) and depth(value) <= 128:
            return value
    except (ValueError, RecursionError):
        pass
    raise Refused(reason)


def url_in(value, wrong, long, query_allowed=True):
    if not isinstance(value, str):
        raise Refused(wrong)
    if len(value.encode("utf-8", "surrogatepass")) > LONGEST or re.search("[\ud800-\udfff]", value):
        raise Refused(long)
    if not split(value, query_allowed):
        raise Refused(wrong)
    return value


def read_resource(document, asked, place=0):
    """The issuer at this place in the metadata of the resource. asked is the identifier that the URL was made from."""
    if not split(asked):
        raise Refused("Expected")
    members = read_object(document, "NoObject")
    if members.only("resource") != asked:
        raise Refused("OtherResource")
    servers = members.only("authorization_servers")
    if not isinstance(servers, list) or isinstance(servers, Members):
        raise Refused("NoList")
    if place >= len(servers):
        raise Refused("NoServer")
    return url_in(servers[place], "NoIssuer", "TooLong", query_allowed=False)


def checked_server(document, issuer):
    if not split(issuer, query_allowed=False):
        raise Refused("BadIssuer")
    members = read_object(document, "BadDocument")
    if members.only("issuer") != issuer:
        raise Refused("OtherIssuer")
    methods = members.only("code_challenge_methods_supported")
    if not isinstance(methods, list) or isinstance(methods, Members) or "S256" not in methods:
        raise Refused("NoPkce")
    name = "authorization_response_iss_parameter_supported"
    promised = members.only(name) if name in dict(members) else False
    if not isinstance(promised, bool):
        raise Refused("BadPromise")
    return members, promised


def check_server(document, issuer):
    """Whether the server promises iss. issuer is the one from read_resource."""
    return checked_server(document, issuer)[1]


def read_endpoint(document, issuer, name):
    """The URL of authorization_endpoint, token_endpoint or registration_endpoint."""
    members, _ = checked_server(document, issuer)
    if name not in dict(members):
        raise Refused("NoEndpoint")
    return url_in(members.only(name), "BadEndpoint", "LongEndpoint")


# The authorization response.

def check_iss(issuer, promised, values):
    """True if iss is right. False if there is none and none was promised: then nothing was checked. values holds every iss."""
    if len(values) > 1:
        raise Refused("Many")
    if not values and promised:
        raise Refused("Missing")
    if values and values[0] != issuer:
        raise Refused("Other")
    return bool(values)''')}
<p>Each function returns its result or raises <code>Refused</code> with the reason. Some things to know:</p>
<ul>
  <li><strong>Give <code>read_challenge</code> all lines of the header</strong>, such as <code>headers.get_all("WWW-Authenticate", [])</code>. One line can hold several challenges, and words inside quotation marks are no parameters.</li>
  <li><strong>If it refuses, go on with the well-known URLs</strong> and without a scope. For every other function, a refusal means to stop.</li>
  <li><strong><code>check_iss</code> returns <code>False</code></strong> if nothing was checked. So <code>if check_iss(...)</code> lets only a right <code>iss</code> through.</li>
  <li><strong>A name that is there twice</strong> in a document is refused if it is one that we read. Programs differ in which one they take.</li>
</ul>

<h2>The same in Node.js</h2>
<p>This needs Node.js 18 or newer and no packages. Save it as <code>mcp_discovery.mjs</code>:</p>
{code(r'''// mcp_discovery.mjs: the checks between a 401 answer and the login. It fetches nothing.
import { isIPv4, isIPv6 } from "node:net";

const LONGEST = 2000; // Bytes of a URL in a document.
const CHARS = "[A-Za-z0-9._~!$&()*+,;=:/-]|%[0-9A-Fa-f]{2}";
const LABEL = "[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?";
const URL_TEXT = new RegExp(`^(https://(\\[[0-9A-Fa-f:.]+\\]|${LABEL}(?:\\.${LABEL})*)(?::([1-9][0-9]{0,4}))?)((?:/(?:${CHARS}|')*)?)((?:\\?(?:${CHARS}|\\?)*)?)$`);
const DOTS = /\/(?:\.|%2[eE]){1,2}(?:\/|$)/;
const TOKEN = "[!#$%&'*+.^_`|~0-9A-Za-z-]+";
const PARAM = `(${TOKEN})[ \\t]*=[ \\t]*(${TOKEN}|"(?:[\\t !#-\\[\\]-~\\x80-\\xff]|\\\\[\\t -~\\x80-\\xff])*")`;
const ONE_PARAM = new RegExp(`^${PARAM}$`);
const CHALLENGE = new RegExp(`^(${TOKEN})(?: +(?:${PARAM}|[A-Za-z0-9._~+/-]+=*))?$`);
const QUOTED_OR_COMMA = /"(?:[^"\\]|\\.)*"?|,/gs;
const SCOPE = /^[!#-\[\]-~]+(?: [!#-\[\]-~]+)*$/;
const IP_LIKE = /^(?:.*\.)?(?:[0-9]+|0x[0-9a-f]*)$/;

// The message is the reason.
export class Refused extends Error {}

function need(good, reason) {
  if (!good) throw new Refused(reason);
}

function goodHost(host) {
  if (host[0] === "[") return isIPv6(host.slice(1, -1));
  return isIPv4(host) || (host.length <= 253 && !IP_LIKE.test(host));
}

// The origin, the path and the query of an https URL without a fragment, or null.
function split(text, queryAllowed = true) {
  const found = typeof text === "string" ? URL_TEXT.exec(text) : null;
  if (!found) return null;
  const [, origin, host, port = "1", path, query] = found;
  if (Number(port) > 65535 || DOTS.test(path) || !goodHost(host) || (query && !queryAllowed)) return null;
  return { origin, path, query };
}

// The scheme and the parameters of each challenge, from the values of all WWW-Authenticate lines.
function challenges(lines) {
  const found = [];
  for (const line of lines) {
    const cuts = [...line.matchAll(QUOTED_OR_COMMA)].filter((match) => match[0] === ",").map((match) => match.index);
    for (const [i, end] of [...cuts, line.length].entries()) {
      const piece = line.slice(i ? cuts[i - 1] + 1 : 0, end).replace(/^[ \t]+/, "").replace(/(?<![ \t])[ \t]+$/, "");
      if (!piece) continue;
      let [, name, value] = ONE_PARAM.exec(piece) ?? [];
      if (!name) {
        const begun = CHALLENGE.exec(piece);
        need(begun, "Malformed");
        [, , name, value] = begun;
        found.push({ scheme: begun[1].toLowerCase(), params: [] });
      }
      if (!name) continue;
      need(found.length, "Malformed");
      found.at(-1).params.push([name.toLowerCase(), value[0] === '"' ? value.slice(1, -1) : value]);
    }
  }
  return found;
}

// The resource_metadata and the scope of the one Bearer challenge. Each may be undefined. asked is the URL of your request.
export function readChallenge(lines, asked, sameOrigin = true) {
  need(split(asked), "Asked");
  const bearers = challenges(lines).filter((one) => one.scheme === "bearer");
  need(bearers.length, "NoBearer");
  need(bearers.length === 1, "ManyBearers");
  const all = (wanted) => bearers[0].params.filter(([name]) => name === wanted).map(([, value]) => value);
  const [urls, scopes] = [all("resource_metadata"), all("scope")];
  need(urls.length < 2 && scopes.length < 2, "Repeated");
  need(![...urls, ...scopes].some((value) => value.includes("\\")), "Escape");
  need(!scopes.length || SCOPE.test(scopes[0]), "Scope");
  need(!urls.length || split(urls[0]), "Metadata");
  need(!urls.length || !sameOrigin || split(urls[0]).origin === split(asked).origin, "OtherOrigin");
  return { resourceMetadata: urls[0], scope: scopes[0] };
}

export function resourceMetadataUrl(resource) {
  const parts = split(resource);
  need(parts, "Identifier");
  return `${parts.origin}/.well-known/oauth-protected-resource${parts.path === "/" ? "" : parts.path}${parts.query}`;
}

// In the order in which to ask.
export function serverMetadataUrls(issuer) {
  const parts = split(issuer, false);
  need(parts, "Identifier");
  const path = parts.path.replace(/\/$/, "");
  const urls = [`${parts.origin}/.well-known/oauth-authorization-server${path}`, `${parts.origin}/.well-known/openid-configuration${path}`];
  return path ? [...urls, `${parts.origin}${path}/.well-known/openid-configuration`] : urls;
}

// A document comes as a Buffer. JSON.parse keeps only the last of two members with one name, so the names are counted here.
function readObject(document, reason) {
  let value;
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(document);
    value = JSON.parse(text);
  } catch {
    throw new Refused(reason);
  }
  need(value !== null && typeof value === "object" && !Array.isArray(value), reason);
  const count = new Map();
  let depth = 0;
  for (const [token, string, colon] of text.matchAll(/("(?:[^"\\]|\\.)*")[ \t\r\n]*(:?)|[[\]{}]/g)) {
    if (string && colon && depth === 1) count.set(JSON.parse(string), (count.get(JSON.parse(string)) ?? 0) + 1);
    if (token === "{" || token === "[") depth += 1;
    if (token === "}" || token === "]") depth -= 1;
    need(depth <= 128, reason);
  }
  return { has: (name) => count.has(name), only: (name) => (count.get(name) === 1 ? value[name] : undefined) };
}

function urlIn(value, wrong, long, queryAllowed = true) {
  need(typeof value === "string", wrong);
  need(Buffer.byteLength(value) <= LONGEST && !/\p{Surrogate}/u.test(value), long);
  need(split(value, queryAllowed), wrong);
  return value;
}

// The issuer at this place in the metadata of the resource. asked is the identifier that the URL was made from.
export function readResource(document, asked, place = 0) {
  need(split(asked), "Expected");
  const members = readObject(document, "NoObject");
  need(members.only("resource") === asked, "OtherResource");
  const servers = members.only("authorization_servers");
  need(Array.isArray(servers), "NoList");
  need(place < servers.length, "NoServer");
  return urlIn(servers[place], "NoIssuer", "TooLong", false);
}

function checkedServer(document, issuer) {
  need(split(issuer, false), "BadIssuer");
  const members = readObject(document, "BadDocument");
  need(members.only("issuer") === issuer, "OtherIssuer");
  const methods = members.only("code_challenge_methods_supported");
  need(Array.isArray(methods) && methods.includes("S256"), "NoPkce");
  const name = "authorization_response_iss_parameter_supported";
  const promised = members.has(name) ? members.only(name) : false;
  need(typeof promised === "boolean", "BadPromise");
  return { members, promised };
}

// Whether the server promises iss. issuer is the one from readResource.
export function checkServer(document, issuer) {
  return checkedServer(document, issuer).promised;
}

// The URL of authorization_endpoint, token_endpoint or registration_endpoint.
export function readEndpoint(document, issuer, name) {
  const { members } = checkedServer(document, issuer);
  need(members.has(name), "NoEndpoint");
  return urlIn(members.only(name), "BadEndpoint", "LongEndpoint");
}

// True if iss is right. False if there is none and none was promised: then nothing was checked. values holds every iss.
export function checkIss(issuer, promised, values) {
  need(values.length < 2, "Many");
  need(values.length || !promised, "Missing");
  need(!values.length || values[0] === issuer, "Other");
  return values.length === 1;
}''')}
<p>With <code>fetch</code>, <code>headers.get("www-authenticate")</code> joins all lines with commas. Give it to <code>readChallenge</code> as a list with one entry. If there is no header, give an empty list.</p>
<p>To see the functions work, save this as <code>try.mjs</code> and run <code>node try.mjs</code>:</p>
{code(r'''import { Refused, checkIss, checkServer, readChallenge, readEndpoint, readResource, resourceMetadataUrl, serverMetadataUrls } from "./mcp_discovery.mjs";

function show(make) {
  try {
    console.log(make());
  } catch (why) {
    if (!(why instanceof Refused)) throw why;
    console.log("refused:", why.message);
  }
}

const asked = "https://mcp.example.com/mcp";
const named = "https://mcp.example.com/.well-known/oauth-protected-resource/mcp";
const resource = Buffer.from(JSON.stringify({ resource: asked, authorization_servers: ["https://auth.example.com/tenant1"] }));
const issuer = readResource(resource, asked);
const server = Buffer.from(JSON.stringify({
  issuer,
  authorization_endpoint: "https://auth.example.com/authorize",
  token_endpoint: "file:///tmp/token",
  code_challenge_methods_supported: ["S256"],
}));

show(() => readChallenge(['Basic realm="a, Bearer scope=b"', `Bearer resource_metadata="${named}", scope="read"`], asked));
show(() => readChallenge(['Bearer resource_metadata="https://10.0.0.1/"'], asked));
show(() => resourceMetadataUrl(asked));
show(() => serverMetadataUrls(issuer));
show(() => readResource(resource, "https://mcp.example.com/other"));
show(() => checkServer(server, issuer));
show(() => checkServer(server, "https://auth.example.com/tenant2"));
show(() => readEndpoint(server, issuer, "authorization_endpoint"));
show(() => readEndpoint(server, issuer, "token_endpoint"));
show(() => checkIss(issuer, false, ["https://evil.example"]));''')}
<p>It prints:</p>
{code(r'''{
  resourceMetadata: 'https://mcp.example.com/.well-known/oauth-protected-resource/mcp',
  scope: 'read'
}
refused: OtherOrigin
https://mcp.example.com/.well-known/oauth-protected-resource/mcp
[
  'https://auth.example.com/.well-known/oauth-authorization-server/tenant1',
  'https://auth.example.com/.well-known/openid-configuration/tenant1',
  'https://auth.example.com/tenant1/.well-known/openid-configuration'
]
refused: OtherResource
false
refused: OtherIssuer
https://auth.example.com/authorize
refused: BadEndpoint
refused: Other''')}

<h2>A whole search</h2>
<p>This Python program goes the way from the 401 to the endpoints, and stops before the login. Save it as <code>find_server.py</code> beside <code>mcp_discovery.py</code>:</p>
{code(r'''"""find_server.py URL [CERTIFICATE]: finds the authorization server of an MCP server and stops before the login."""
import http.client
import ssl
import sys
from urllib.parse import urlsplit

from mcp_discovery import (Refused, check_server, read_challenge, read_endpoint, read_resource,
                           resource_metadata_url, server_metadata_urls, split)

ASK = b'{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
CONTEXT = ssl.create_default_context(cafile=sys.argv[2] if len(sys.argv) > 2 else None)


def get(url, method="GET", body=None, headers={}):
    """One request. It checks the certificate and follows no redirect."""
    parts = urlsplit(url)
    line = http.client.HTTPSConnection(parts.netloc, timeout=10, context=CONTEXT)
    try:
        line.request(method, (parts.path or "/") + ("?" + parts.query if parts.query else ""), body, headers)
        answer = line.getresponse()
        return answer.status, answer.headers, answer.read(100_001)
    except (OSError, http.client.HTTPException) as why:
        sys.exit(f"stop: no answer from {url}: {why}")
    finally:
        line.close()


def first_document(urls):
    """The first URL with a document, and the document. Goes on only after a clear "there is nothing here"."""
    for url in urls:
        status, headers, body = get(url, headers={"Accept": "application/json"})
        is_json = headers.get_content_type() == "application/json"
        if status == 200 and is_json and len(body) <= 100_000:
            return url, body
        if not (400 <= status <= 499 or (status == 200 and not is_json)):
            sys.exit(f"stop: status {status} or too long at {url}")
        print("nothing at", url)
    sys.exit("stop: there is no metadata")


def main(asked):
    if not split(asked):
        raise Refused("Asked")
    status, headers, _ = get(asked, "POST", ASK, {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    if status != 401:
        sys.exit(f"stop: status {status} and not 401")
    try:
        named, scope = read_challenge(headers.get_all("WWW-Authenticate", []), asked)
    except Refused as why:
        print("header not used:", why)
        named = scope = None
    origin = split(asked)[0]
    places = {named: asked} if named else {}  # Each URL, and the resource that the document there has to name.
    places.setdefault(resource_metadata_url(asked), asked)
    places.setdefault(resource_metadata_url(origin), origin)
    url, document = first_document(places)
    issuer = read_resource(document, places[url])  # The first one. If there are more, choose one that you know.
    _, document = first_document(server_metadata_urls(issuer))
    promised = check_server(document, issuer)
    login, token = (read_endpoint(document, issuer, name) for name in ("authorization_endpoint", "token_endpoint"))
    print("issuer:  ", issuer)
    print("login at:", login)
    print("token at:", token)
    print("iss:     ", "promised" if promised else "not promised")
    print("scope:   ", scope)


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Refused as why:
        sys.exit(f"stop: refused, {why}")''')}
<p>It does not look at the address that it connects to, because we use it on our own computer below. Add that check before you give it URLs of strangers.</p>

<h2>Test your own client</h2>
<p>This server has 15 MCP servers in it. Most have one mistake. It listens only on your own computer, and it is only for tests. Save it as <code>wrong_server.py</code>:</p>
{code(r'''"""wrong_server.py PORT [CERTIFICATE KEY]: MCP servers and login servers with one mistake each, to test a client."""
import json
import ssl
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlencode, urlsplit

PORT = int(sys.argv[1])
SCHEME = "https" if sys.argv[2:] else "http"
HOME, OTHER = f"{SCHEME}://127.0.0.1:{PORT}", f"{SCHEME}://localhost:{PORT}"  # Two origins, and both lead here.
CASES = {  # And what a client must not ask for.
    "right": [],
    "no-hint": [],
    "two-schemes": [],
    "html": [],
    "same-issuer": [],
    "other-origin": ["trap"],
    "other-resource": ["metadata", "openid", "authorize", "token"],
    "other-issuer": ["authorize", "token"],
    "no-pkce": ["authorize", "token"],
    "file-url": ["token"],
    "error-500": ["openid", "authorize", "token"],
    "redirect": ["trap"],
    "wrong-iss": ["token"],
    "missing-iss": ["token"],
    "token-redirect": ["trap"],
}
KINDS = {"oauth-protected-resource": "resource", "oauth-authorization-server": "metadata", "openid-configuration": "openid"}


def case_in(url):
    return next((part for part in urlsplit(url).path.split("/") if part in CASES), None)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url, case = urlsplit(self.path), case_in(self.path)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        parts = url.path.split("/")
        what = "trap" if "trap" in parts else next((KINDS[part] for part in parts if part in KINDS), parts[-1])
        asked = dict(parse_qsl(body if what == "token" else url.query))
        token = (self.headers.get("Authorization") or "").replace("Bearer ", "")
        wrong = case and what in CASES[case]
        if what == "mcp" and token not in ("", f"token-{case}"):
            wrong, what = True, f"mcp with {token}"
        if what == "authorize" and asked.get("client_id", "").startswith("client-") and asked["client_id"] != f"client-{case}":
            wrong, what = True, f"authorize with {asked['client_id']}"
        print("WRONG" if wrong else "   ok", case or url.path, what, flush=True)
        make = getattr(self, f"page_{what}", None) if case else None
        if make:
            make(case, f"{HOME}/{case}", asked, body)
        else:
            self.answer(404, {})

    do_POST = do_GET

    def page_mcp(self, case, here, asked, body):
        if self.headers.get("Authorization"):
            return self.answer(200, {"jsonrpc": "2.0", "id": 1, "result": {"tools": []}})
        hint = f'Bearer resource_metadata="{HOME}/.well-known/oauth-protected-resource/{case}/mcp", scope="read"'
        lines = {
            "no-hint": ["Bearer"],
            "two-schemes": ['Basic realm="a, Bearer scope=wrong"', hint],
            "other-origin": [f'Bearer resource_metadata="{OTHER}/trap/{case}"'],
        }.get(case, [hint])
        self.answer(401, {}, [("WWW-Authenticate", line) for line in lines])

    def page_resource(self, case, here, asked, body):
        resource = f"{HOME}/right/mcp" if case == "other-resource" else f"{here}/mcp"
        issuer = f"{HOME}/right/login" if case == "same-issuer" else f"{here}/login"
        self.answer(200, {"resource": resource, "authorization_servers": [issuer]})

    def page_metadata(self, case, here, asked, body):
        if case == "html":
            self.answer(200, "<p>Welcome</p>")
        elif case == "error-500":
            self.answer(500, {})
        elif case == "redirect":
            self.answer(307, {}, [("Location", f"{OTHER}/trap/{case}")])
        else:
            self.page_openid(case, here, asked, body)

    def page_openid(self, case, here, asked, body):
        server = {
            "issuer": f"{HOME}/right/login" if case == "other-issuer" else f"{here}/login",
            "authorization_endpoint": "file:///wrong" if case == "file-url" else f"{here}/authorize",
            "token_endpoint": f"{here}/token",
            "registration_endpoint": f"{here}/register",
            "response_types_supported": ["code"],
            "authorization_response_iss_parameter_supported": True,
        }
        if case != "no-pkce":
            server["code_challenge_methods_supported"] = ["S256"]
        self.answer(200, server)

    page_trap = page_openid

    def page_register(self, case, here, asked, body):
        self.answer(201, {**json.loads(body), "client_id": f"client-{case}"})

    def page_authorize(self, case, here, asked, body):
        back = asked.get("redirect_uri", "")
        if urlsplit(back).scheme != "http" or urlsplit(back).hostname not in ("127.0.0.1", "localhost", "::1"):
            return self.answer(400, {"error": "only for clients on this computer"})
        result = {"code": "test-code", "state": asked.get("state", ""), "iss": f"{here}/login"}
        if case == "wrong-iss":
            result["iss"] = f"{HOME}/right/login"
        if case == "missing-iss":
            del result["iss"]
        self.answer(303, {}, [("Location", back + ("&" if "?" in back else "?") + urlencode(result))])

    def page_token(self, case, here, asked, body):
        if case == "token-redirect":
            return self.answer(307, {}, [("Location", f"{OTHER}/trap/{case}")])
        token = f"token-{case_in(asked.get('resource', ''))}"
        self.answer(200, {"access_token": token, "token_type": "Bearer", "expires_in": 600})

    def answer(self, status, value, headers=()):
        body = value if isinstance(value, str) else json.dumps(value)
        self.send_response(status)
        self.send_header("Content-Type", "text/html" if body.startswith("<") else "application/json")
        self.send_header("Content-Length", str(len(body)))
        for name, text in headers:
            self.send_header(name, text)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *_):
        pass


server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
if SCHEME == "https":
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(*sys.argv[2:])
    server.socket = context.wrap_socket(server.socket, server_side=True)
print("\n".join(f"{HOME}/{case}/mcp" for case in CASES), flush=True)
server.serve_forever()''')}
<p>If your client accepts http for your own computer, start it with <code>python3 wrong_server.py 8099</code>. For https, make a certificate for a few days first:</p>
{code(r'''openssl req -x509 -newkey rsa:2048 -nodes -days 7 -subj "/CN=test" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" -keyout key.pem -out certificate.pem''')}
{code(r'''python3 wrong_server.py 8443 certificate.pem key.pem''')}
<p>It prints 15 addresses. Connect your client to each of them, and sign in where it lets you. Your client has to trust <code>certificate.pem</code>. Node.js does if you set <code>NODE_EXTRA_CA_CERTS=certificate.pem</code>. Delete both files after the test.</p>
<p>The server prints a line for each request. <strong><code>WRONG</code> means that your client asked for something that it should not ask for.</strong> These are the cases:</p>
<ul>
  <li><strong><code>right</code>, <code>no-hint</code>, <code>two-schemes</code>, <code>html</code>:</strong> nothing is wrong, and the login should work. In <code>html</code>, the first URL for the authorization server gives a web page.</li>
  <li><strong><code>same-issuer</code>:</strong> sign in at <code>right</code> first. This server names the same issuer. If you see <code>mcp with token-right</code>, your client looks up tokens by issuer alone. If you see <code>token-None</code>, it did not send <code>resource</code>.</li>
  <li><strong><code>other-origin</code>:</strong> the header names a URL on another origin. Our advice is not to fetch it. The login should work without it.</li>
  <li><strong><code>other-resource</code>, <code>other-issuer</code>, <code>no-pkce</code>, <code>file-url</code>:</strong> a document is wrong, and the client has to stop.</li>
  <li><strong><code>error-500</code>, <code>redirect</code>:</strong> by our advice, the client stops here too.</li>
  <li><strong><code>wrong-iss</code>, <code>missing-iss</code>:</strong> the client must not send the code. This server always promises <code>iss</code>.</li>
  <li><strong><code>token-redirect</code>:</strong> the token endpoint answers with a redirect to another origin. The client must not follow it.</li>
</ul>
<p>In every case, <code>authorize with client-right</code> means that the client ID of one authorization server went to another one. The server does not look at PKCE or <code>state</code>.</p>
<p>In a second terminal, try our program:</p>
{code(r'''for case in right no-hint two-schemes html same-issuer other-origin other-resource other-issuer no-pkce file-url error-500 redirect; do
  echo "== $case"
  python3 find_server.py "https://127.0.0.1:8443/$case/mcp" certificate.pem 2>&1
done''')}
<p>It finds the endpoints in the first six cases, and in the other six it prints:</p>
{code(r'''== other-resource
stop: refused, OtherResource
== other-issuer
stop: refused, OtherIssuer
== no-pkce
stop: refused, NoPkce
== file-url
stop: refused, BadEndpoint
== error-500
stop: status 500 or too long at https://127.0.0.1:8443/.well-known/oauth-authorization-server/error-500/login
== redirect
stop: status 307 or too long at https://127.0.0.1:8443/.well-known/oauth-authorization-server/redirect/login''')}

<h3>Headers and answers</h3>
<p>If you have a reader of your own for <code>WWW-Authenticate</code>, give it these lines. The request went to <code>https://mcp.example.com/mcp</code>:</p>
{code(r'''Bearer resource_metadata="https://mcp.example.com/m", scope="a b"   ->  the URL and the scope "a b"
Basic realm="x", Bearer scope="a"                                   ->  the scope "a"
Bearer error_description="needs scope=b", scope="a"                 ->  the scope "a"
Bearer error_description="\", scope=b", scope="a"                   ->  the scope "a"
Bearer x_scope="b", SCOPE="a"                                       ->  the scope "a"
Bearer scope="a", Basic scope="b"                                   ->  the scope "a"
Bearer                                                              ->  nothing
Basic realm="x"                                                     ->  refused, NoBearer
Bearer scope="a", Bearer scope="b"                                  ->  refused, ManyBearers
Bearer scope="a", scope="b"                                         ->  refused, Repeated
Bearer scope="a                                                     ->  refused, Malformed
Bearer resource_metadata=https://mcp.example.com/m                  ->  refused, Malformed
Bearer resource_metadata="http://mcp.example.com/m"                 ->  refused, Metadata
Bearer resource_metadata="https://mcp.example.com@evil.example/m"   ->  refused, Metadata
Bearer resource_metadata="https://mcp.example.com.evil.example/m"   ->  refused, OtherOrigin''')}

<h2>What did we test?</h2>
<p>Both programs decide like our library below. We compared them with the model in <a href="{CORE}/blob/v0.26.0/mcpmeta/tests/reference.py">the library's tests</a> on 600,000 generated inputs, of which 408,677 were different ones. They were URLs, headers, documents and responses, and the reasons were compared too. There was no difference, with Python 3.9.6, 3.10.21, 3.12.14, 3.13.15, 3.14.7 and 3.15.3 and with Node.js 18.20.8, 20.20.2, 22.24.0, 24.20.0, 24.24.0 and 26.11.1. In the library, you choose how long a URL in a document may be. The programs take 2,000 bytes. This is a test and not a proof.</p>
<p>We ran <code>find_server.py</code> and <code>wrong_server.py</code> with five of these versions of Python. For the cases after the login page, we used a small client of our own with these functions. The server found nothing wrong with it. We also wrote a careless client in two forms, and together they got <code>WRONG</code> in each of the last 11 cases. We tried no other client.</p>

<h2>When an honest server is refused</h2>
<p>This happens. Do not switch the check off, because then it protects nobody. Most cases have a better way:</p>
<ul>
  <li><strong>One slash at the end.</strong> The list says <code>https://auth.example.com</code>, and the document says <code>https://auth.example.com/</code>, or the other way round. Call <code>check_server</code> once more with the other text. Both have the same well-known URLs, so this document is the right one for both. From then on, use the text in the document, also for <code>iss</code>. Try no other change.</li>
  <li><strong>The same for <code>resource</code></strong>, but only if the address has no path: <code>https://mcp.example.com</code> and <code>https://mcp.example.com/</code>. With a path, <code>/mcp</code> and <code>/mcp/</code> are two resources.</li>
  <li><strong>The document without the path names the full URL.</strong> You may call <code>read_resource</code> once more with the full URL. This is our choice, and RFC 9728 does not allow it. What is left is that the host itself says it about the URL that you asked for.</li>
  <li><strong>There is no metadata of the resource.</strong> The <a href="https://modelcontextprotocol.io/specification/2025-03-26/basic/authorization#authorization-base-url">MCP version of March 2025</a> took the address of the MCP server without its path as the authorization server. For such an old server you can call <code>check_server</code> with this address as the issuer. Do it only if each URL clearly answered that there is nothing. Never do it after a refusal. Do not guess <code>/authorize</code> and <code>/token</code>.</li>
  <li><strong><code>http://localhost:3000</code></strong> while you develop. The functions accept only https. Keep a list of exact origins that the developer wrote, and allow http only for these. Compare everything else as before.</li>
  <li><strong><code>NoPkce</code>.</strong> Some servers support PKCE and do not say so. You get this reason only after the issuer was right, so you can tell the person exactly what is missing. If you need the server, write its issuer and its endpoints into your settings by hand, and send <code>S256</code> all the same.</li>
  <li><strong>The issuer has a gap in it</strong>, such as <code>{{tenantid}}</code>. This document names no issuer, and the refusal is right. Use the issuer of the one tenant.</li>
</ul>

<h2>With a proved library in Rattle</h2>
<p><a href="https://github.com/anthropics/rattle">Rattle</a> is a language whose compiler checks proofs about your code. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <a href="{CORE}/tree/v0.26.0/mcpmeta">mcpmeta</a> is in Core from version 0.26.0. This is a whole program, <code>src/main.rt</code>:</p>
{code(r'''#![total]

use stack_mcpmeta::{Iss, Reach, check_iss, check_server, read_challenge, read_resource};

ghost { use Rattle.stack_mcpmeta.specs as mcpmeta };
ghost { use Rattle.stack_mcpmeta.types as answers };

/// Whether the code in an authorization response may be used. `issuer` and `promised` were stored with `state`, and `iss` holds
/// every value of that name. `own_redirect`: the response came to a redirect URI that belongs to this authorization server alone.
fn accept_response(issuer: &[u8], promised: bool, own_redirect: bool, iss: &[&[u8]]) -> bool
    ensures right {
        result ≡ true
            → mcpmeta.AtIss issuer.now promised iss.now (Ok answers.Same)
                ⊎ ((own_redirect ≡ true) × mcpmeta.AtIss issuer.now promised iss.now (Ok answers.NotSent))
    }
    ensures compared { mcpmeta.AtIss issuer.now promised iss.now (Ok answers.Same) → result ≡ true }
    ensures not_sent { own_redirect ≡ true → mcpmeta.AtIss issuer.now promised iss.now (Ok answers.NotSent) → result ≡ true }
{
    match check_iss(issuer, promised, iss) {
        Ok(Iss::Same) => true,
        Ok(Iss::NotSent) => own_redirect,
        Err(_) => false,
    }
}

fn main() -> u8 {
    let asked = b"https://mcp.example.com/mcp";
    let header: &[u8] = b"Bearer resource_metadata=\"https://mcp.example.com/.well-known/oauth-protected-resource/mcp\", scope=\"read\"";
    let hint = match read_challenge(&[header], asked, Reach::SameOrigin) {
        Ok(it) => it.resource_metadata.is_some(),
        Err(_) => false,
    };

    // What the two metadata URLs gave.
    let resource = b"{\"resource\":\"https://mcp.example.com/mcp\",\"authorization_servers\":[\"https://auth.example.com\"]}";
    let server = b"{\"issuer\":\"https://auth.example.com\",\"code_challenge_methods_supported\":[\"S256\"],\"authorization_response_iss_parameter_supported\":true}";

    let mut buffer = [0u8; 2000];
    let Ok(size) = read_resource(resource, asked, 0, &mut buffer) else { return 1; };
    if size > 2000 {
        return 2;
    }
    let issuer = &buffer[..size];
    let Ok(promised) = check_server(server, issuer) else { return 3; };

    let right = accept_response(issuer, promised, false, &[b"https://auth.example.com"]);
    let mixed_up = accept_response(issuer, promised, false, &[b"https://evil.example"]);
    let missing = accept_response(issuer, promised, false, &[]);
    if hint && right && !mixed_up && !missing { 0 } else { 4 }
}''')}
<p>The lines with <code>ensures</code> are the contract. The proof is short, because the library has done the work. This is <code>proofs/Lib.antt</code>:</p>
{code(r'''from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)''')}
<p>Give <code>true</code> for <code>own_redirect</code> only if you are sure that nobody else can register a client with this redirect URI. If you are not sure, give <code>false</code>. The library also makes the URLs, with <code>resource_metadata_url</code> and <code>server_metadata_url</code>, and reads the endpoints, with <code>read_endpoint</code>.</p>
<p>To start from a finished project, with its proof, run:</p>
{code(f'''{INSTALL}
rattle-stack setup signin --with mcpmeta''')}
<p>Its <code>named_server</code> reads the issuer, <code>sign_in_at</code> checks the metadata of the authorization server and reads the two endpoints, and <code>response_accepted</code> is the function above.</p>

<h2>What the proof says</h2>
<p>For every issuer and every response, and not only for the ones that we tried:</p>
<ul>
  <li><strong><code>right</code>:</strong> if the function returns <code>true</code>, then the response has one <code>iss</code> and it is the stored issuer. Or it has none, none was promised, and you said that the redirect URI belongs to this server alone.</li>
  <li><strong><code>compared</code> and <code>not_sent</code>:</strong> in these two cases it does return <code>true</code>. So it refuses no good response.</li>
  <li><strong>In the library itself</strong>, each public function returns exactly what our <a href="{CORE}/blob/v0.26.0/mcpmeta/specs/Defs.antt">written definition</a> says, and cannot panic. The definition quotes the RFCs and the MCP specification.</li>
</ul>
<p>We changed the program so that it accepts every response without a promised <code>iss</code>, and the prover refused it at <code>right</code>. For the listing above we ran the quick check of the proofs, which Rattle calls a trial, and it passed. We have not run a full build of this listing alone.</p>

<h2>What the proof does not say</h2>
<ul>
  <li><strong>Nothing about the other side.</strong> A bad server can pass every check with its own name. That is why the person has to see the hosts.</li>
  <li><strong>Nothing about your client.</strong> The library fetches nothing and stores nothing. The keys for your tokens, the redirects, the addresses, <code>state</code> and the browser are up to you.</li>
  <li><strong>Nothing about the programs in Python and Node.js.</strong> They are tested against the model, and not proved.</li>
</ul>
<p>We attacked the library before its release, with 113 wrong programs and definitions. The prover refused 95. Of the 18 that it accepted, 14 were wrong definitions for the header with code that agreed, and 4 could leave the address of a refused server in the output. All 18 are fixed. The worst mistakes were not in the code. They were in our README, such as the key for access tokens above. <a href="{CORE}/blob/v0.26.0/docs/contract-attacks/round-17.md">The report</a> has all of them. We attacked our own work. No independent review. Rattle is a research toolchain, and nobody has audited the library.</p>""",
    ),
    dict(
        slug="check-a-dpop-proof-on-your-server",
        question="How do I check a DPoP proof on my server?",
        summary="How a server checks a DPoP proof from RFC 9449, so that a stolen access token is not enough, with functions in Python and Node.js to copy and a program to test your server.",
        answer=("Ask for exactly one <code>DPoP</code> header, and check its signature with the public key in its own header. Then compare <code>htm</code>, <code>htu</code>, <code>iat</code> and <code>ath</code> with the request and the access token. "
                "The step that matters most: compare the thumbprint of that key with <code>cnf.jkt</code> in the access token, because everybody can make a right proof with a key of their own. "
                "Then put the proof into a store that refuses it the second time. Refuse a token that is tied to a key if it comes as <code>Bearer</code>. "
                "Below are functions in Python and Node.js, a program to test your server, and a proved library for Rattle."),
        body=f"""<h2>What is a DPoP proof?</h2>
<p>A bearer token works for everybody who has it, such as somebody who reads your log files. With DPoP, from <a href="https://www.rfc-editor.org/rfc/rfc9449">RFC 9449</a>, the access token is tied to a key pair of the client. For each request, the client signs a small token with its private key. This is the proof. A thief who has only the access token cannot make one.</p>
{code(r'''GET /data HTTP/1.1
Host: api.example.com
Authorization: DPoP ACCESS-TOKEN
DPoP: HEADER.CLAIMS.SIGNATURE''')}
<p>HEADER and CLAIMS are base64url texts of these two:</p>
{code(r'''{"typ": "dpop+jwt", "alg": "ES256", "jwk": {"kty": "EC", "crv": "P-256", "x": "...", "y": "..."}}
{"jti": "a random text", "htm": "GET", "htu": "https://api.example.com/data", "iat": 1798900000, "ath": "the hash of the access token"}''')}
<p>The access token has the other half. It is the hash of the public key, which is called the thumbprint (<a href="https://www.rfc-editor.org/rfc/rfc7638">RFC 7638</a>):</p>
{code(r'''{"sub": "...", "exp": 1798900600, "cnf": {"jkt": "0ZcOCORZNYy-DWpqq30jZyJGHTN0d2HglBV3uiguA4I"}}''')}
<p><a href="https://www.rfc-editor.org/rfc/rfc9700#section-2.2.1">RFC 9700</a> says that servers should tie access tokens to their sender, with DPoP or with client certificates.</p>

<h2>What goes wrong in practice?</h2>
<p>All of these were found in real software. Each one is public and fixed, and we read each one on 2 January 2027.</p>
<ul>
  <li><strong>The key of the proof is not compared with the right thing.</strong> A library for Solid compared a field that the sender can write, and not the hash of the key (<a href="https://github.com/advisories/GHSA-xmh9-rg6f-j3mr">GHSA-xmh9-rg6f-j3mr</a>, fixed in identity-token-verifier 0.5.2). Duende IdentityServer did not check <code>cnf</code> well enough in its local APIs, so a leaked token worked without the key (<a href="https://github.com/advisories/GHSA-v9xq-2mvm-x8xc">CVE-2024-49755</a>, fixed in 7.0.8).</li>
  <li><strong>The key has a private part.</strong> PyJWT took a key with <code>x</code> of one person and <code>d</code> of another one, and checked signatures with <code>d</code>. A server that made the thumbprint from <code>x</code> then accepted a thief (<a href="https://github.com/advisories/GHSA-x33g-cr3x-6449">CVE-2026-102275</a>, fixed in 2.15.0). The library liboauth2 accepted proofs with a private key in them, which the RFC forbids (<a href="https://github.com/advisories/GHSA-3pf6-g4x4-jm46">CVE-2026-54431</a>, fixed in 2.3.0).</li>
  <li><strong>The store forgets.</strong> In Spring Security, the list of used proofs had a fixed size. An attacker could fill it until an entry fell out, and then send the old proof again (<a href="https://spring.io/security/cve-2026-41707">CVE-2026-41707</a>, fixed in 7.0.7 and 7.1.1, and in 6.5.12 for customers).</li>
  <li><strong>The store says "new" for an old proof.</strong> Keycloak asked the database how many rows had changed. In its stateless mode with MySQL or MariaDB, the driver counted in another way, and replays passed (<a href="https://github.com/keycloak/keycloak/security/advisories/GHSA-xpwp-2pcm-8xq3">CVE-2026-90997</a>, fixed in 26.7.4).</li>
  <li><strong>A refresh token is good without its key.</strong> With some settings, the authorization server in Spring Security gave out new access tokens that were tied to no key (<a href="https://spring.io/security/cve-2026-59467">CVE-2026-59467</a>, fixed in 7.0.10, 7.1.4 and 7.2.1).</li>
  <li><strong>A huge key keeps the server busy.</strong> The sender chooses the key in the proof. With a very large RSA key, one check took seconds in web-token for PHP (<a href="https://github.com/web-token/jwt-framework/security/advisories/GHSA-96f8-m4jr-72xj">CVE-2026-137560</a>, fixed in 3.4.13, 4.0.9, 4.1.11 and 4.2.6).</li>
</ul>

<h2>What do I check, and in which order?</h2>
<p>RFC 9449 lists the checks in <a href="https://www.rfc-editor.org/rfc/rfc9449#section-4.3">section 4.3</a> and allows any order. This one works well for a request to your API:</p>
<ol>
  <li><strong>One <code>Authorization</code> header.</strong> Refuse two with status 400, also if one of them is right (<a href="https://www.rfc-editor.org/rfc/rfc9449#figure-19">figure 19</a>). Refuse a token that stands in the query or the body too.</li>
  <li><strong>The access token itself:</strong> its signature, dates, issuer and audience. A proof does not replace this. If you ask the authorization server by introspection, look first whether <code>active</code> is <code>true</code>. For a token that is revoked, the answer is only <code>{{"active": false}}</code> (<a href="https://www.rfc-editor.org/rfc/rfc7662#section-2.2">RFC 7662</a>). It has no <code>cnf</code>, so it looks like a token that is tied to nothing.</li>
  <li><strong>What the token is tied to.</strong> If it has <code>cnf</code>, it may come only with the scheme <code>DPoP</code>. As <code>Bearer</code> <a href="https://www.rfc-editor.org/rfc/rfc9449#section-7.2">you must refuse it</a>, or a thief just writes another word. If <code>cnf</code> is there and has no good <code>jkt</code>, refuse the token.</li>
  <li><strong>Exactly one <code>DPoP</code> header.</strong> Do not take the first of two.</li>
  <li><strong>The header of the proof.</strong> <code>typ</code> is <code>dpop+jwt</code>, so that no other signed token can pass as a proof. <code>alg</code> is on your own short list and is asymmetric: never <code>none</code>, never <code>HS256</code>. There is one <code>jwk</code>, its type fits <code>alg</code>, and it has no <code>d</code>, which is the private part.</li>
  <li><strong>The signature</strong>, with the key in <code>jwk</code>. Everywhere else it is a mistake to trust a key that comes with the message. Here it is right, because step 10 gives the key its meaning.</li>
  <li><strong><code>htm</code> and <code>htu</code>:</strong> the method and the URL of this request. The URL has a part of its own below.</li>
  <li><strong><code>nonce</code></strong>, if you use nonces, and then <strong><code>iat</code></strong>. We take 300 seconds for the past and 60 for the future. Clocks of honest clients are often ahead, and with 5 seconds you lose some of them.</li>
  <li><strong><code>ath</code>:</strong> the base64url text of the SHA-256 hash of this access token. Missing is as bad as wrong.</li>
  <li><strong>The thumbprint of the key is <code>cnf.jkt</code>.</strong> Make it yourself, from the same numbers that checked the signature.</li>
  <li><strong>The store:</strong> this proof was not used before.</li>
</ol>
<p>Do nothing for the request before the last step has passed: change no data, give out no token, and use up no code.</p>

<h3>Where do I get the URL from?</h3>
<p><code>htu</code> has to be the URL of the request without query and fragment. Your program often sees another URL than the client, so you put it together:</p>
<ul>
  <li><strong>Scheme, host and port come from your configuration.</strong> Never take them from <code>Host</code> or <code>X-Forwarded-Host</code>. The sender writes these. With them, a proof that was made for another server passes at yours. If you have several names, look the name up in your own list, and refuse one that is not there.</li>
  <li><strong>The path is the one that the client sent</strong>, before a proxy or a framework has changed it. If the proxy takes <code>/api</code> away, put it back. In Node.js it is <code>request.url</code>, and in Express <a href="https://expressjs.com/en/5x/api/request/"><code>req.originalUrl</code></a>. In ASGI it is <a href="https://asgi.readthedocs.io/en/latest/specs/www.html#http-connection-scope"><code>raw_path</code></a>, if the server gives it. <code>PATH_INFO</code> in WSGI is already decoded.</li>
  <li><strong>Cut off the query and the fragment on both sides.</strong></li>
  <li><strong>Make both sides equal before you compare.</strong> The RFC says that servers should do this. The case of scheme and host does not count, <code>:443</code> is the same as no port for https, no path is <code>/</code>, <code>%74</code> is <code>t</code>, and <code>%2f</code> is <code>%2F</code>. But <code>%2F</code> is never <code>/</code>, and in a path the case counts, and so does each slash. We do not resolve <code>/../</code>, because programs do that in different ways.</li>
  <li><strong>Your router has to read the same path.</strong> If it takes <code>/files/a%2Fb</code> and <code>/files/a/b</code> for one page, the proof names one and you serve the other. Refuse paths with <code>%2F</code>, <code>//</code> or <code>/../</code> if you do not need them. Refuse a <code>#</code> in the path too.</li>
</ul>

<h3>How long do I keep a used proof?</h3>
<p>Whoever sees a request can send it again until the proof is too old. Only your store stops this. <a href="https://www.rfc-editor.org/rfc/rfc9449#section-11.1">The RFC</a> does not force you to have one, so this is where servers differ most.</p>
<ul>
  <li><strong>Keep the hash of the thumbprint and <code>jti</code> together.</strong> Then an entry is always small, and one client cannot use up the <code>jti</code> of another.</li>
  <li><strong>Look and insert in one step.</strong> If you ask "is it there?" and then insert, two requests at the same time both hear no.</li>
  <li><strong>Keep the entry through the whole last second.</strong> In the second <code>iat + 300</code> the proof still passes. A lifetime of <code>iat + 300 - now</code> seconds ends just then, and the proof works once more. Add one second, and some more for clocks that differ. Our functions add 60.</li>
  <li><strong>Count from <code>iat</code> and not from now.</strong> If the clock of the client is 60 seconds ahead, the proof lives for 360 seconds.</li>
  <li><strong>If the store is full or does not answer, refuse the request.</strong> Never throw out an entry that still counts.</li>
  <li><strong>Insert only after all other checks</strong>, or everybody can fill the store. At the token endpoint everybody can make right proofs, so limit the requests there.</li>
  <li><strong>All processes that serve the same API need the same store.</strong> In Redis, <a href="https://redis.io/docs/latest/commands/set/"><code>SET key 1 NX EXAT time</code></a> is one step, with <code>until + 61</code> as the time. Only the answer <code>OK</code> means new. Set the memory policy to <code>noeviction</code>. Redis copies to its replicas a moment later, so an entry can get lost when a replica takes over. In SQL, make the hash the primary key, insert, and take the error for a second row as "used". We have tried neither of the two for this page.</li>
  <li><strong>If a gateway checks the proof and your server does it again</strong> with the same store, the second check always refuses. Let one of them do it.</li>
</ul>

<h3>Do I need nonces?</h3>
<p>The client writes <code>iat</code>. So somebody who can use its key for one minute can sign proofs for next month. A nonce from your server stops that (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-11.2">11.2</a>). Without nonces, give out access tokens with a short life, because <code>ath</code> ties each proof to one token.</p>
<ul>
  <li>If the nonce is missing or unknown, answer <code>use_dpop_nonce</code> and send a new one in the header <code>DPoP-Nonce</code>. The client comes again.</li>
  <li>If you use nonces, <a href="https://www.rfc-editor.org/rfc/rfc9449#section-11.3">never let a proof without one pass</a>.</li>
  <li>Nobody may be able to guess them. Ours are an HMAC of the current 150 seconds, and the one before is good too. So you store nothing for them. They do not replace the store, because a nonce may be used many times.</li>
  <li>The nonces of an authorization server and of an API are different ones. Use two secrets.</li>
</ul>

<h2>Functions in Python</h2>
<p>This needs Python 3.9.5 or newer and the package <a href="https://pypi.org/project/cryptography/">cryptography</a>, because Python itself has no signatures. We ran it with cryptography 51.0.1. It takes ES256 and EdDSA with Ed25519. Save it as <code>dpop_check.py</code>:</p>
{code(r'''"""dpop_check.py: checks a DPoP proof (RFC 9449) on the server. Needs the package cryptography."""
import base64
import hashlib
import hmac
import ipaddress
import json
import re
import threading
import time
from collections import namedtuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, utils
from cryptography.hazmat.primitives.hashes import SHA256

NEW_KEY = object()  # For jkt: nothing is tied to a key yet, so every key is right.
Proof = namedtuple("Proof", "jkt replay until")

P = 2**255 - 19
ORDER_8 = 0x7A03AC9277FDC74EC6CC392CFA53202A0F67100D760B3CBA4FD84D3D706A17C7
SMALL = (0, 1, P - 1, ORDER_8, P - ORDER_8)  # Ed25519 keys with these numbers are weak: everybody can sign for them.
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
SITE = re.compile(rf"(https?)://(\[[0-9a-f:.]+\]|{LABEL}(?:\.{LABEL})*)(?::([1-9][0-9]{{0,4}}))?")
IP_LIKE = re.compile(r"(?:.*\.)?(?:[0-9]+|0x[0-9a-f]*)")


class Refused(Exception):
    """The text is the reason."""


def need(good, reason):
    if not good:
        raise Refused(reason)


# Base64url and JSON, read strictly.

def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def decode(text):
    """The bytes, or None if this is not exactly the base64url text of them."""
    if not re.fullmatch("[A-Za-z0-9_-]*", text) or len(text) % 4 == 1:
        return None
    data = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    return data if encode(data) == text else None


class Members(list):
    """The names and values of an object. A dict would hide a name that is there twice."""

    def all(self, name):
        return [value for key, value in self if key == name]

    def text(self, name):
        """The string of this name, or None if it is missing, there twice, or no text."""
        found = self.all(name)
        return found[0] if len(found) == 1 and is_text(found[0]) else None


def is_text(value):
    return isinstance(value, str) and not re.search("[\ud800-\udfff]", value)


def no_constant(text):
    raise ValueError(text)  # NaN and Infinity are no JSON.


def depth(value):
    inner = [item for _, item in value] if isinstance(value, Members) else value
    return 1 + max(map(depth, inner), default=0) if isinstance(inner, list) else 0


def read_object(data):
    """The Members of a JSON object, or None."""
    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=Members, parse_constant=no_constant,
                           parse_int=lambda text: float(text) if text[0] == "-" else int(text))
        return value if isinstance(value, Members) and depth(value) <= 128 else None
    except (ValueError, RecursionError):
        return None


# The URL.

def site(text):
    """Scheme, host and port of an origin, or None."""
    found = SITE.fullmatch(text.lower())
    if not found:
        return None
    scheme, host, port = found.groups()
    port = int(port or {"http": 80, "https": 443}[scheme])
    try:
        if host[0] == "[":
            host = ipaddress.IPv6Address(host[1:-1])
        elif IP_LIKE.fullmatch(host):
            host = ipaddress.IPv4Address(host)
    except ValueError:
        return None
    return (scheme, host, port) if port <= 65535 and len(str(host)) <= 253 else None


def path_units(path):
    """The characters of a path. %74 is t, %2f is %2F, and an escaped slash stays escaped."""
    units = []
    for unit in re.findall(r"%[0-9A-Fa-f]{2}|.", path or "/", re.DOTALL):
        char = chr(int(unit[1:], 16)) if len(unit) == 3 else ""
        units.append(char if re.fullmatch("[A-Za-z0-9._~-]", char) else unit.upper() if char else unit)
    return units


def same_url(origin, target, htu):
    """Whether htu is the URL of the request. Queries and fragments do not count."""
    htu = re.split("[?#]", htu.encode().decode("latin-1"), maxsplit=1)[0]  # Servers give target in Latin-1 too.
    parts = re.fullmatch(r"([^/]*//[^/]*)(/.*)?", htu, re.DOTALL)
    here = site(origin)
    return bool(parts and here) and site(parts[1]) == here and path_units(parts[2]) == path_units(re.split("[?#]", target, maxsplit=1)[0])


# The key and the signature.

def read_key(jwk, alg):
    """A function that checks a signature, and the thumbprint of the key."""
    need(isinstance(jwk, Members) and not jwk.all("d"), "BadKey")  # d is the private part.
    kind, curve, names = {"ES256": ("EC", "P-256", "xy"), "EdDSA": ("OKP", "Ed25519", "x")}[alg]
    need(jwk.text("kty") == kind and jwk.text("crv") == curve, "BadKey")
    need(not jwk.all("use") or jwk.text("use") == "sig", "BadKey")
    need(not jwk.all("alg") or jwk.text("alg") in (alg, curve), "BadKey")
    if jwk.all("key_ops"):
        ops = jwk.all("key_ops")
        need(len(ops) == 1 and isinstance(ops[0], list) and not isinstance(ops[0], Members) and "verify" in ops[0], "BadKey")
    numbers = [decode(jwk.text(name) or "") for name in names]
    need(all(number is not None and len(number) == 32 for number in numbers), "BadKey")
    members = {"crv": curve, "kty": kind, **{name: jwk.text(name) for name in names}}
    thumbprint = hashlib.sha256(json.dumps(members, separators=(",", ":")).encode()).digest()

    if alg == "EdDSA":
        y = int.from_bytes(numbers[0], "little") % 2**255
        need(y < P and y not in SMALL, "WeakKey")
        return ed25519.Ed25519PublicKey.from_public_bytes(numbers[0]).verify, thumbprint
    try:
        key = ec.EllipticCurvePublicNumbers(*(int.from_bytes(number, "big") for number in numbers), ec.SECP256R1()).public_key()
    except ValueError:
        raise Refused("BadKey") from None

    def verify(signature, text):
        r, s = (int.from_bytes(half, "big") for half in (signature[:32], signature[32:]))
        key.verify(utils.encode_dss_signature(r, s), text, ec.ECDSA(SHA256()))
    return verify, thumbprint


def is_type(value, name):
    """Whether typ or cty names this type. The case and "application/" in front do not count."""
    return is_text(value) and value.lower() in (name, "application/" + name)


def read_header(text, algs):
    data = decode(text)
    need(data is not None and len(data) <= 1024, "Malformed")
    header = read_object(data)
    need(header is not None, "Header")
    alg = header.text("alg")
    need(alg in ("ES256", "EdDSA") and alg in algs, "Algorithm")
    need(len(header.all("jwk")) == 1, "NoKey")
    return header, *read_key(header.all("jwk")[0], alg)


def read_claims(header, payload, now, future):
    """The claims, after the rules that hold for every JSON Web Token."""
    names = [name for name, _ in header]
    member = dict(header)
    need(len(set(names)) == len(names) and all(map(is_text, names)), "Jwt")
    need(isinstance(member.get("kid", ""), str) and "crit" not in member, "Jwt")
    need(is_type(member.get("typ"), "dpop+jwt") and not is_type(member.get("cty"), "jwt"), "Jwt")
    claims = read_object(payload) if len(payload) <= 4096 else None
    need(claims is not None and not claims.all("aud"), "Jwt")
    for name in ("iss", "sub", "jti"):
        need(len(claims.all(name)) <= 1 and all(isinstance(value, str) for value in claims.all(name)), "Jwt")
    for name in ("exp", "nbf", "iat"):  # Whole numbers, and True is none.
        need(len(claims.all(name)) <= 1 and all(type(value) is int and value < 2**64 for value in claims.all(name)), "Jwt")
    need(all(now < value + future for value in claims.all("exp")), "Jwt")
    need(all(value <= now + future for value in claims.all("nbf")), "Jwt")
    return claims


def check(lines, method, origin, target, now, jkt, token=None, *, past=300, future=60, algs=("ES256", "EdDSA"), nonces=None):
    """All checks of RFC 9449, 4.3. Returns the thumbprint of the key, what to remember, and the last second in which the proof passes.

    lines: the values of all DPoP headers. origin: from your configuration. target: the path as the client sent it.
    jkt: the thumbprint that the access token, refresh token or code is tied to, or NEW_KEY.
    token: the access token, if the request has one. nonces: those that are good now, or None if you use none.
    """
    if token is not None and jkt is NEW_KEY or isinstance(nonces, str):
        raise ValueError("An access token needs the thumbprint that it is tied to, and nonces is a list.")
    need(lines, "Missing")
    need(len(lines) == 1, "Repeated")
    parts = lines[0].split(".")
    need(len(parts) > 1, "Malformed")
    header, verify, thumbprint = read_header(parts[0], algs)
    payload, signature = (decode(part) for part in parts[1:]) if len(parts) == 3 else (None, None)
    need(payload is not None and signature is not None and len(signature) == 64, "Jwt")
    try:
        verify(signature, f"{parts[0]}.{parts[1]}".encode())
    except InvalidSignature:
        raise Refused("Jwt") from None
    claims = read_claims(header, payload, now, future)

    jti, htu, iat = claims.text("jti"), claims.text("htu"), claims.all("iat")
    need(jti is not None, "Jti")
    need(claims.text("htm") == method, "Method")
    need(htu is not None and same_url(origin, target, htu), "Url")
    nonce = claims.text("nonce")
    need(nonces is None or nonce is not None and nonce in nonces, "Nonce")
    need(iat, "NoTime")
    need(now <= iat[0] + past, "Old")
    need(iat[0] <= now + future, "Early")
    if token is not None:
        need(claims.text("ath") == encode(hashlib.sha256(token.encode()).digest()), "TokenHash")
    need(jkt is NEW_KEY or jkt == encode(thumbprint), "OtherKey")
    return Proof(encode(thumbprint), hashlib.sha256(thumbprint + jti.encode()).hexdigest(), iat[0] + past)


# What your server keeps.

class Store:
    """The proofs that were used, for one process. Several processes need a store that they share."""

    def __init__(self, most=100_000, margin=60):
        self.seen, self.most, self.margin, self.clean, self.lock = {}, most, margin, 0, threading.Lock()

    def add(self, proof, now):
        """Look and insert in one step. Refuses a proof that was used."""
        with self.lock:
            if now >= self.clean:
                self.clean = now + 10
                self.seen = {replay: until for replay, until in self.seen.items() if now <= until + self.margin}
            need(proof.replay not in self.seen, "Replay")
            need(len(self.seen) < self.most, "Full")  # Never throw out an entry that still counts.
            self.seen[proof.replay] = proof.until


def good_nonces(secret, now, seconds=150):
    """The nonces that are good now. Hand out the first. secret: 32 random bytes of this server."""
    return [encode(hmac.new(secret, b"dpop nonce %d" % (now // seconds - back), hashlib.sha256).digest()) for back in (0, 1)]


# A request to your API.

def binding(claims):
    """The thumbprint that an access token is tied to, or None if it is tied to nothing."""
    if "cnf" not in claims:
        return None
    jkt = claims["cnf"].get("jkt") if isinstance(claims["cnf"], dict) else None
    need(isinstance(jkt, str) and len(decode(jkt) or b"") == 32, "BadToken")
    return jkt


def protect(authorization, lines, method, origin, target, read_token, store, *, allow_bearer=False, **more):
    """The claims of the access token, if the request may pass.

    authorization: the values of all Authorization headers. read_token: your function from a token to its claims, which
    checks the token itself and gives None for a bad one. more: nonces, past, future and algs, as for check.
    """
    need(authorization, "NoToken")
    need(len(authorization) == 1, "TwoTokens")
    found = re.fullmatch(r"(dpop|bearer) +([A-Za-z0-9._~+/-]+=*)", authorization[0], re.IGNORECASE)
    need(found, "BadToken")
    scheme, token = found[1].lower(), found[2]
    claims = read_token(token)
    need(claims is not None and claims.get("active", True) is True, "BadToken")
    jkt = binding(claims)
    if scheme == "bearer":
        need(allow_bearer and jkt is None and str(claims.get("token_type", "")).lower() != "dpop", "BadToken")
        return claims
    need(jkt is not None, "BadToken")
    now = int(time.time())
    store.add(check(lines, method, origin, target, now, jkt, token, **more), now)
    return claims


def answer(reason):
    """The status and the error code for a refusal at your API."""
    return {
        "NoToken": (401, None),
        "TwoTokens": (400, "invalid_request"),
        "BadToken": (401, "invalid_token"),
        "OtherKey": (401, "invalid_token"),
        "Nonce": (401, "use_dpop_nonce"),
        "Full": (503, None),
    }.get(reason, (401, "invalid_dpop_proof"))''')}
<p>Some things to know:</p>
<ul>
  <li><strong><code>protect</code> is the function for your API.</strong> It does all steps above, and returns the claims or raises <code>Refused</code>. <code>answer</code> gives the status and the error code for the reason. <code>check</code> is for the token endpoint.</li>
  <li><strong><code>read_token</code> is yours.</strong> It checks the access token and returns its claims, or <code>None</code>. <a href="../check-a-json-web-token-with-proved-code/">Another guide</a> shows what belongs to that for a JSON Web Token.</li>
  <li><strong>Give all values of a header as a list</strong>, and find out what your framework does with two. Some join them with a comma, and some keep only one and say nothing.</li>
  <li><strong><code>Store</code> is for one process.</strong> For several, write a class with the same function <code>add</code> over a store that they share.</li>
  <li><strong>If <code>origin</code> is wrong</strong>, for example with a slash at its end, every proof is refused with <code>Url</code>. Try one right proof when your program starts.</li>
  <li><strong>Count the reasons in your logs</strong>, without the proofs and the tokens.</li>
</ul>

<h2>The same in Node.js</h2>
<p>This needs Node.js 18.3 or newer and no packages. Save it as <code>dpop_check.mjs</code>:</p>
{code(r'''// dpop_check.mjs: checks a DPoP proof (RFC 9449) on the server. Needs no packages.
import { createHash, createHmac, createPublicKey, verify as verifySignature } from "node:crypto";
import { isIPv4, isIPv6 } from "node:net";

export const NEW_KEY = Symbol("new key"); // For jkt: nothing is tied to a key yet, so every key is right.

const P = 2n ** 255n - 19n;
const ORDER_8 = 0x7a03ac9277fdc74ec6cc392cfa53202a0f67100d760b3cba4fd84d3d706a17c7n;
const SMALL = [0n, 1n, P - 1n, ORDER_8, P - ORDER_8]; // Ed25519 keys with these numbers are weak: everybody can sign for them.
const LABEL = "[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?";
const SITE = new RegExp(`^(https?)://(\\[[0-9a-f:.]+\\]|${LABEL}(?:\\.${LABEL})*)(?::([1-9][0-9]{0,4}))?$`);
const IP_LIKE = /^(?:.*\.)?(?:[0-9]+|0x[0-9a-f]*)$/;

// The message is the reason.
export class Refused extends Error {}

function need(good, reason) {
  if (!good) throw new Refused(reason);
}

// Base64url and JSON, read strictly.

// The bytes, or null if this is not exactly the base64url text of them.
function decode(text) {
  if (!/^[A-Za-z0-9_-]*$/.test(text)) return null;
  const data = Buffer.from(text, "base64url");
  return data.toString("base64url") === text ? data : null;
}

// The names and the JSON texts of the members of an object, or null. JSON.parse would hide a name that is there twice.
function readObject(data) {
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(data);
    const value = JSON.parse(text);
    if (value === null || typeof value !== "object" || Array.isArray(value)) return null;
  } catch {
    return null;
  }
  const members = [];
  let [depth, name, start] = [0, null, 0];
  for (const { 0: token, index } of text.matchAll(/"(?:[^"\\]|\\.)*"|[[\]{}:,]/g)) {
    if (depth === 1 && name === null && token[0] === '"') name = JSON.parse(token);
    else if (depth === 1 && token === ":") start = index + 1;
    else if (depth === 1 && name !== null && /[,}]/.test(token[0])) {
      members.push([name, text.slice(start, index).trim()]);
      name = null;
    }
    if (token === "{" || token === "[") depth += 1;
    if (token === "}" || token === "]") depth -= 1;
    if (depth > 128) return null;
  }
  return members;
}

const all = (members, name) => members.filter(([key]) => key === name).map(([, value]) => value);
const isText = (value) => typeof value === "string" && !/\p{Surrogate}/u.test(value);

// The string of this name, or undefined if it is missing, there twice, or no text.
function textOf(members, name) {
  const found = all(members, name);
  const value = found.length === 1 ? JSON.parse(found[0]) : undefined;
  return isText(value) ? value : undefined;
}

// The URL.

// Scheme, host and port of an origin as one text, or null.
function site(text) {
  const found = SITE.exec(text.toLowerCase());
  if (!found) return null;
  let [, scheme, host, port = scheme === "https" ? "443" : "80"] = found;
  if (host[0] === "[") {
    if (!isIPv6(host.slice(1, -1))) return null;
    host = new URL(`http://${host}`).hostname; // One text for each address.
  } else if (IP_LIKE.test(host) && !isIPv4(host)) return null;
  return Number(port) <= 65535 && host.length <= 253 ? `${scheme} ${host} ${port}` : null;
}

// The characters of a path. %74 is t, %2f is %2F, and an escaped slash stays escaped.
function pathUnits(path) {
  const units = (path || "/").match(/%[0-9A-Fa-f]{2}|[^]/g).map((unit) => {
    if (unit.length < 3) return unit;
    const char = String.fromCharCode(parseInt(unit.slice(1), 16));
    return /[A-Za-z0-9._~-]/.test(char) ? char : unit.toUpperCase();
  });
  return JSON.stringify(units);
}

// Whether htu is the URL of the request. Queries and fragments do not count.
function sameUrl(origin, target, htu) {
  const text = Buffer.from(htu).toString("latin1").split(/[?#]/)[0]; // Node gives target in Latin-1 too.
  const parts = /^([^/]*\/\/[^/]*)(\/.*)?$/s.exec(text);
  const here = site(origin);
  return Boolean(parts && here) && site(parts[1]) === here && pathUnits(parts[2]) === pathUnits(target.split(/[?#]/)[0]);
}

// The key and the signature.

// The key, and its thumbprint.
function readKey(text, alg) {
  const jwk = readObject(Buffer.from(text));
  need(jwk && !all(jwk, "d").length, "BadKey"); // d is the private part.
  const [kty, crv, names] = { ES256: ["EC", "P-256", ["x", "y"]], EdDSA: ["OKP", "Ed25519", ["x"]] }[alg];
  need(textOf(jwk, "kty") === kty && textOf(jwk, "crv") === crv, "BadKey");
  need(!all(jwk, "use").length || textOf(jwk, "use") === "sig", "BadKey");
  need(!all(jwk, "alg").length || [alg, crv].includes(textOf(jwk, "alg")), "BadKey");
  if (all(jwk, "key_ops").length) {
    const ops = all(jwk, "key_ops").map((value) => JSON.parse(value));
    need(ops.length === 1 && Array.isArray(ops[0]) && ops[0].includes("verify"), "BadKey");
  }
  need(names.every((name) => decode(textOf(jwk, name) ?? "")?.length === 32), "BadKey");
  const members = { crv, kty, ...Object.fromEntries(names.map((name) => [name, textOf(jwk, name)])) };
  if (alg === "EdDSA") {
    const y = BigInt(`0x${decode(members.x).reverse().toString("hex")}`) % 2n ** 255n;
    need(y < P && !SMALL.includes(y), "WeakKey");
  }
  try {
    const key = createPublicKey({ key: members, format: "jwk" }); // Only the members that are in the thumbprint.
    return { key, thumbprint: createHash("sha256").update(JSON.stringify(members)).digest() };
  } catch {
    throw new Refused("BadKey");
  }
}

// Whether typ or cty names this type. The case and "application/" in front do not count.
const isType = (value, name) => isText(value) && [name, `application/${name}`].includes(value.toLowerCase());

function readHeader(text, algs) {
  const data = decode(text);
  need(data && data.length <= 1024, "Malformed");
  const header = readObject(data);
  need(header, "Header");
  const alg = textOf(header, "alg");
  need(["ES256", "EdDSA"].includes(alg) && algs.includes(alg), "Algorithm");
  need(all(header, "jwk").length === 1, "NoKey");
  return { header, alg, ...readKey(all(header, "jwk")[0], alg) };
}

// The claims, after the rules that hold for every JSON Web Token.
function readClaims(header, payload, now, future) {
  const names = header.map(([name]) => name);
  need(new Set(names).size === names.length && names.every(isText), "Jwt");
  need((all(header, "kid")[0] ?? '"')[0] === '"' && !names.includes("crit"), "Jwt");
  need(isType(textOf(header, "typ"), "dpop+jwt") && !isType(textOf(header, "cty"), "jwt"), "Jwt");
  const claims = payload.length <= 4096 ? readObject(payload) : null;
  need(claims && !all(claims, "aud").length, "Jwt");
  for (const name of ["iss", "sub", "jti"]) {
    need(all(claims, name).length <= 1 && all(claims, name).every((value) => value[0] === '"'), "Jwt");
  }
  for (const name of ["exp", "nbf", "iat"]) { // Whole numbers, and 1.0 is none.
    const values = all(claims, name);
    need(values.length <= 1 && values.every((value) => /^(0|[1-9][0-9]*)$/.test(value) && BigInt(value) < 2n ** 64n), "Jwt");
  }
  need(all(claims, "exp").every((value) => now < Number(value) + future), "Jwt");
  need(all(claims, "nbf").every((value) => Number(value) <= now + future), "Jwt");
  return claims;
}

// All checks of RFC 9449, 4.3. Returns the thumbprint of the key, what to remember, and the last second in which the proof passes.
//
// lines: the values of all DPoP headers. origin: from your configuration. target: the path as the client sent it.
// jkt: the thumbprint that the access token, refresh token or code is tied to, or NEW_KEY.
// token: the access token, if the request has one. nonces: those that are good now, or undefined if you use none.
export function check({ lines, method, origin, target, now, jkt, token, past = 300, future = 60, algs = ["ES256", "EdDSA"], nonces }) {
  if ((token !== undefined && jkt === NEW_KEY) || (nonces !== undefined && !Array.isArray(nonces))) {
    throw new TypeError("An access token needs the thumbprint that it is tied to, and nonces is a list.");
  }
  need(lines?.length, "Missing");
  need(lines.length === 1, "Repeated");
  const parts = lines[0].split(".");
  need(parts.length > 1, "Malformed");
  const { header, alg, key, thumbprint } = readHeader(parts[0], algs);
  const [payload, signature] = parts.length === 3 ? [decode(parts[1]), decode(parts[2])] : [];
  need(payload && signature?.length === 64, "Jwt");
  const options = alg === "ES256" ? { key, dsaEncoding: "ieee-p1363" } : key;
  need(verifySignature(alg === "ES256" ? "sha256" : null, Buffer.from(`${parts[0]}.${parts[1]}`), options, signature), "Jwt");
  const claims = readClaims(header, payload, now, future);

  const [jti, htm, htu, nonce, ath] = ["jti", "htm", "htu", "nonce", "ath"].map((name) => textOf(claims, name));
  const iat = Number(all(claims, "iat")[0]);
  need(jti !== undefined, "Jti");
  need(htm === method, "Method");
  need(htu !== undefined && sameUrl(origin, target, htu), "Url");
  need(nonces === undefined || (nonce !== undefined && nonces.includes(nonce)), "Nonce");
  need(!Number.isNaN(iat), "NoTime");
  need(now <= iat + past, "Old");
  need(iat <= now + future, "Early");
  if (token !== undefined) need(ath === createHash("sha256").update(token).digest("base64url"), "TokenHash");
  need(jkt === NEW_KEY || jkt === thumbprint.toString("base64url"), "OtherKey");
  const replay = createHash("sha256").update(thumbprint).update(jti).digest("hex");
  return { jkt: thumbprint.toString("base64url"), replay, until: iat + past };
}

// What your server keeps.

// The proofs that were used, for one process. Several processes need a store that they share.
export class Store {
  constructor(most = 100_000, margin = 60) {
    Object.assign(this, { seen: new Map(), most, margin, clean: 0 });
  }

  // Look and insert in one step, without an await between. Refuses a proof that was used.
  add({ replay, until }, now) {
    if (now >= this.clean) {
      this.clean = now + 10;
      for (const [key, last] of this.seen) if (now > last + this.margin) this.seen.delete(key);
    }
    need(!this.seen.has(replay), "Replay");
    need(this.seen.size < this.most, "Full"); // Never throw out an entry that still counts.
    this.seen.set(replay, until);
  }
}

// The nonces that are good now. Hand out the first. secret: 32 random bytes of this server.
export function goodNonces(secret, now, seconds = 150) {
  return [0, 1].map((back) => createHmac("sha256", secret).update(`dpop nonce ${Math.floor(now / seconds) - back}`).digest("base64url"));
}

// A request to your API.

// The thumbprint that an access token is tied to, or null if it is tied to nothing.
export function binding(claims) {
  if (!Object.hasOwn(claims, "cnf")) return null;
  const jkt = claims.cnf?.jkt;
  need(typeof jkt === "string" && decode(jkt)?.length === 32, "BadToken");
  return jkt;
}

// The claims of the access token, if the request may pass.
//
// authorization: the values of all Authorization headers. readToken: your function from a token to its claims, which checks
// the token itself and gives null for a bad one. more: nonces, past, future and algs, as for check.
export async function protect({ authorization, lines, method, origin, target, readToken, store, allowBearer = false, ...more }) {
  need(authorization?.length, "NoToken");
  need(authorization.length === 1, "TwoTokens");
  const found = /^(dpop|bearer) +([A-Za-z0-9._~+/-]+=*)$/i.exec(authorization[0]);
  need(found, "BadToken");
  const [scheme, token] = [found[1].toLowerCase(), found[2]];
  const claims = await readToken(token);
  need(claims && (claims.active ?? true) === true, "BadToken");
  const jkt = binding(claims);
  if (scheme === "bearer") {
    need(allowBearer && jkt === null && String(claims.token_type ?? "").toLowerCase() !== "dpop", "BadToken");
    return claims;
  }
  need(jkt !== null, "BadToken");
  const now = Math.floor(Date.now() / 1000);
  await store.add(check({ ...more, lines, method, origin, target, now, jkt, token }), now);
  return claims;
}

// The status and the error code for a refusal at your API.
export function answer(reason) {
  return {
    NoToken: [401, null],
    TwoTokens: [400, "invalid_request"],
    BadToken: [401, "invalid_token"],
    OtherKey: [401, "invalid_token"],
    Nonce: [401, "use_dpop_nonce"],
    Full: [503, null],
  }[reason] ?? [401, "invalid_dpop_proof"];
}''')}
<p>In Node.js, <code>request.headers</code> keeps the first of two <code>Authorization</code> headers and <a href="https://nodejs.org/api/http.html#messageheaders">drops the other one</a>. Use <code>request.headersDistinct</code>, as the small server below does.</p>

<h2>What do I answer?</h2>
<p>At your API, answer with status 401 and the header <code>WWW-Authenticate: DPoP error="...", algs="ES256 EdDSA"</code> (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-7.1">7.1</a>). At the token endpoint, answer with status 400 and <code>{{"error": "..."}}</code>.</p>
<ul>
  <li><strong><code>invalid_dpop_proof</code>:</strong> the proof is wrong. The RFC has no code for a proof that was used before. We take this one.</li>
  <li><strong><code>invalid_token</code>:</strong> the token is wrong, or it is tied to another key. At the token endpoint the RFC names no code for another key, and we suggest <code>invalid_grant</code>.</li>
  <li><strong><code>use_dpop_nonce</code>:</strong> together with one <code>DPoP-Nonce</code> header. Nobody should cache such an answer.</li>
  <li><strong>No error code</strong> if the request had no token at all.</li>
</ul>
<p>For clients in a browser, name <code>WWW-Authenticate</code> and <code>DPoP-Nonce</code> in <code>Access-Control-Expose-Headers</code>, or they never see them.</p>

<h2>What is different at the token endpoint?</h2>
<p>There the client gets its tokens, and the proof has no <code>ath</code>. Call <code>check</code> without <code>token</code>, and then <code>add</code> of your store. What you give for <code>jkt</code> decides everything:</p>
{code(r'''proof = check(lines, "POST", ORIGIN, "/token", now, jkt)  # jkt: NEW_KEY, or the thumbprint that you stored.
STORE.add(proof, now)
# Now use up the code or the refresh token, and make an access token with {"cnf": {"jkt": proof.jkt}}.''')}
<ul>
  <li><strong><code>NEW_KEY</code> only if nothing is tied to a key yet.</strong> Else a thief of the refresh token signs with a key of their own and gets a good access token. If you look a thumbprint up and find nothing, the functions refuse <code>None</code> and <code>undefined</code>, and that is right.</li>
  <li><strong>A request without a <code>DPoP</code> header is no way around this.</strong> Refuse it if the code or the refresh token is tied to a key, or if the client is registered with <code>dpop_bound_access_tokens</code>.</li>
  <li><strong>Tie the refresh token of a public client to the key too.</strong> This is <a href="https://www.rfc-editor.org/rfc/rfc9449#section-5">a must</a>. A client with a secret has to log in with each refresh token anyway, and its refresh tokens are not tied.</li>
  <li><strong>Answer with <code>"token_type": "DPoP"</code></strong>, and say in your metadata what you take: <code>"dpop_signing_alg_values_supported": ["ES256", "EdDSA"]</code>.</li>
  <li><strong><code>dpop_jkt</code></strong> in the authorization request ties the code to a key. Store it with the code and give it as <code>jkt</code>. With pushed requests (PAR), the client can send a <code>DPoP</code> header instead. Check that proof and store its thumbprint. If a request has both and they differ, refuse it (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-10.1">10.1</a>).</li>
  <li><strong>Check the proof before you use up the code.</strong> A client that gets <code>use_dpop_nonce</code> comes again with the same code.</li>
</ul>
<p><a href="../check-oauth-redirect-uris-and-pkce/">Another guide</a> has the other checks of this endpoint.</p>

<h2>A small server to try it</h2>
<p>This server gives a token to everybody who asks, so use it only for tests. It listens only on your own computer. Save it as <code>right_server.py</code> beside <code>dpop_check.py</code>:</p>
{code(r'''"""right_server.py PORT [nonces]: a small API that checks DPoP proofs. Only for tests: everybody gets a token."""
import json
import secrets
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from dpop_check import NEW_KEY, Refused, Store, answer, check, good_nonces, protect

PORT = int(sys.argv[1])
ORIGIN = f"http://127.0.0.1:{PORT}"  # What clients write. Never take it from the request.
SECRET = secrets.token_bytes(32) if "nonces" in sys.argv else None
STORE, TOKENS = Store(), {}


def read_token(token):
    """The claims of a good token, or None. With a JWT, check the signature, exp, iss and aud here."""
    claims = TOKENS.get(token)
    return claims if claims and time.time() < claims["exp"] else None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        now = int(time.time())
        nonces = good_nonces(SECRET, now) if SECRET else None
        proofs, tokens = self.headers.get_all("DPoP", []), self.headers.get_all("Authorization", [])
        headers = {"Cache-Control": "no-store", **({"DPoP-Nonce": nonces[0]} if nonces else {})}
        at_token = self.path == "/token"
        try:
            if "#" in self.path:
                return self.reply(400, {}, headers)
            if at_token:  # No login here. With a refresh token, give the stored thumbprint and not NEW_KEY.
                proof = check(proofs, self.command, ORIGIN, self.path, now, NEW_KEY, nonces=nonces)
                STORE.add(proof, now)
                token = secrets.token_urlsafe(32)
                TOKENS[token] = {"sub": "test", "exp": now + 600, "cnf": {"jkt": proof.jkt}}
                return self.reply(200, {"access_token": token, "token_type": "DPoP", "expires_in": 600}, headers)
            claims = protect(tokens, proofs, self.command, ORIGIN, self.path, read_token, STORE, nonces=nonces)
            self.reply(200, {"hello": claims["sub"]}, headers)
        except Refused as why:
            print("refused:", why, flush=True)
            status, error = answer(str(why))
            if at_token:
                return self.reply(503 if status == 503 else 400, {"error": error}, headers)
            if status != 503:
                headers["WWW-Authenticate"] = "DPoP " + (f'error="{error}", ' if error else "") + 'algs="ES256 EdDSA"'
            self.reply(status, {"error": error}, headers)

    do_POST = do_GET

    def reply(self, status, value, headers):
        body = json.dumps(value).encode()
        self.send_response(status)
        for name, text in {**headers, "Content-Type": "application/json", "Content-Length": str(len(body))}.items():
            self.send_header(name, text)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print("listening on", ORIGIN, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()''')}
<p>And the same for Node.js, <code>right_server.mjs</code>:</p>
{code(r'''// right_server.mjs PORT [nonces]: the same small API. Only for tests: everybody gets a token.
import { randomBytes } from "node:crypto";
import { createServer } from "node:http";
import { NEW_KEY, Refused, Store, answer, check, goodNonces, protect } from "./dpop_check.mjs";

const port = Number(process.argv[2]);
const origin = `http://127.0.0.1:${port}`; // What clients write. Never take it from the request.
const secret = process.argv.includes("nonces") ? randomBytes(32) : null;
const store = new Store();
const tokens = new Map();

// The claims of a good token, or null. With a JWT, check the signature, exp, iss and aud here.
function readToken(token) {
  const claims = tokens.get(token);
  return claims && Date.now() / 1000 < claims.exp ? claims : null;
}

const server = createServer(async (request, response) => {
  const now = Math.floor(Date.now() / 1000);
  const nonces = secret ? goodNonces(secret, now) : undefined;
  // request.headers joins two DPoP headers and hides a second Authorization header. headersDistinct does not.
  const { dpop: lines, authorization } = request.headersDistinct;
  const { method, url: target } = request;
  const headers = { "Content-Type": "application/json", "Cache-Control": "no-store", ...(nonces && { "DPoP-Nonce": nonces[0] }) };
  const reply = (status, value) => response.writeHead(status, headers).end(JSON.stringify(value));
  try {
    if (target.includes("#")) return reply(400, {});
    if (target === "/token") { // No login here. With a refresh token, give the stored thumbprint and not NEW_KEY.
      const proof = check({ lines, method, origin, target, now, jkt: NEW_KEY, nonces });
      store.add(proof, now);
      const token = randomBytes(32).toString("base64url");
      tokens.set(token, { sub: "test", exp: now + 600, cnf: { jkt: proof.jkt } });
      return reply(200, { access_token: token, token_type: "DPoP", expires_in: 600 });
    }
    const claims = await protect({ authorization, lines, method, origin, target, readToken, store, nonces });
    reply(200, { hello: claims.sub });
  } catch (why) {
    console.log("refused:", why.message);
    if (!(why instanceof Refused)) return reply(500, {});
    const [status, error] = answer(why.message);
    if (target === "/token") return reply(status === 503 ? 503 : 400, { error });
    if (status !== 503) headers["WWW-Authenticate"] = `DPoP ${error ? `error="${error}", ` : ""}algs="ES256 EdDSA"`;
    reply(status, { error });
  }
});
server.listen(port, "127.0.0.1", () => console.log("listening on", origin));''')}

<h2>Test your own server</h2>
<p>This program is a client. It sends right proofs, and wrong ones with one mistake each, and says whether your server answered well. It sends only to your own computer. Save it as <code>try_dpop.py</code>:</p>
{code(r'''"""try_dpop.py: sends right and wrong DPoP proofs to a server on this computer. Needs the package cryptography.

key [ed25519]        makes key.pem, a key for tests
proof METHOD URL     prints a proof, to get an access token with. Put a nonce in the variable NONCE if the server wants one
test METHOD URL      tests. Put the access token in the variable TOKEN
"""
import argparse
import base64
import hashlib
import hmac
import http.client
import json
import os
import re
import secrets
import sys
import threading
import time
from urllib.parse import urlsplit

from cryptography.hazmat.primitives import hashes, serialization as form
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, utils


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def dump(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


class Key:
    def __init__(self, private):
        self.private, public = private, private.public_key()
        if isinstance(private, ed25519.Ed25519PrivateKey):
            raw = form.Encoding.Raw
            self.alg = "EdDSA"
            self.jwk = {"kty": "OKP", "crv": "Ed25519", "x": encode(public.public_bytes(raw, form.PublicFormat.Raw))}
            self.d = encode(private.private_bytes(raw, form.PrivateFormat.Raw, form.NoEncryption()))
        else:
            numbers = public.public_numbers()
            x, y = (encode(number.to_bytes(32, "big")) for number in (numbers.x, numbers.y))
            self.alg, self.jwk = "ES256", {"kty": "EC", "crv": "P-256", "x": x, "y": y}
            self.d = encode(private.private_numbers().private_value.to_bytes(32, "big"))
        self.jkt = encode(hashlib.sha256(dump(self.jwk)).digest())

    def sign(self, text):
        if self.alg == "EdDSA":
            return self.private.sign(text)
        r, s = utils.decode_dss_signature(self.private.sign(text, ec.ECDSA(hashes.SHA256())))
        return r.to_bytes(32, "big") + s.to_bytes(32, "big")

    def another(self):
        new = ed25519.Ed25519PrivateKey.generate() if self.alg == "EdDSA" else ec.generate_private_key(ec.SECP256R1())
        return Key(new)


def jwt(key, claims, sign=None, **header):
    text = encode(dump({"typ": "dpop+jwt", "alg": key.alg, "jwk": key.jwk, **header})) + "." + encode(dump(claims))
    return text + "." + encode((sign or key.sign)(text.encode()))


def proof_claims(method, url, **more):
    return {"jti": secrets.token_urlsafe(16), "htm": method, "htu": re.split("[?#]", url)[0], "iat": int(time.time()), **more}


class Tester:
    def __init__(self, key, options):
        self.key, self.method, self.token, self.body = key, options.method, os.environ.get("TOKEN", ""), options.body
        self.past, self.nonce, self.wrong = options.past, None, 0
        self.to = urlsplit(options.url)
        if self.to.hostname not in ("127.0.0.1", "localhost", "::1"):
            sys.exit("This program sends only to your own computer.")
        self.target = (self.to.path or "/") + ("?" + self.to.query if self.to.query else "")
        self.public = (options.origin or f"{self.to.scheme}://{self.to.netloc}") + self.target

    def proof(self, key=None, leave=(), sign=None, header={}, **claims):
        ath = encode(hashlib.sha256(self.token.encode()).digest())
        nonce = {"nonce": self.nonce} if self.nonce else {}
        claims = {**proof_claims(self.method, self.public, ath=ath, **nonce), **claims}
        return jwt(key or self.key, {name: value for name, value in claims.items() if name not in leave}, sign, **header)

    def send(self, proofs, authorization=None, **extra):
        """One request. Returns the status and the error code, and keeps a new nonce."""
        kind = http.client.HTTPSConnection if self.to.scheme == "https" else http.client.HTTPConnection
        line = kind(self.to.hostname, self.to.port, timeout=20)
        try:
            line.putrequest(self.method, self.target, skip_host="Host" in extra)
            headers = [("Authorization", value) for value in authorization or [f"DPoP {self.token}"]]
            headers += [("DPoP", value) for value in proofs] + [(name.replace("_", "-"), value) for name, value in extra.items()]
            if self.body is not None:
                headers += [("Content-Type", "application/json"), ("Accept", "application/json, text/event-stream")]
            body = (self.body or "").encode()
            for name, value in headers + [("Content-Length", str(len(body)))]:
                line.putheader(name, value)
            line.endheaders(body)
            reply = line.getresponse()
            self.nonce = reply.headers.get("DPoP-Nonce") or self.nonce
            found = re.search(r'error="([^"]*)"', ", ".join(reply.headers.get_all("WWW-Authenticate", [])))
            return reply.status, found[1] if found else ""
        except (OSError, http.client.HTTPException) as why:
            return 0, repr(why)
        finally:
            line.close()

    def ask(self, make):
        """Send what make returns. If only the nonce was old, make it again, as every client does."""
        result = self.send(**make())
        return self.send(**make()) if result[1] == "use_dpop_nonce" else result

    def tell(self, good, result, title, word="WRONG"):
        self.wrong += not good and word == "WRONG"
        print(f"{'ok' if good else word:5} {result[0]:3} {result[1]:20} {title}", flush=True)

    def passes(self, title, word="WRONG", **claims):
        result = self.ask(lambda: dict(proofs=[self.proof(**claims)]))
        self.tell(200 <= result[0] <= 299, result, title, word)

    def refused(self, title, make, allowed=(400, 401)):
        result = self.ask(make)
        self.tell(result[0] in allowed, result, title)

    def run(self):
        self.ask(lambda: dict(proofs=[self.proof()]))  # To get a nonce.
        result = self.send([self.proof()])
        if not 200 <= result[0] <= 299:
            sys.exit(f"The right request was refused: {result}. Is the token tied to key.pem? Is the public origin right?")
        now, token = int(time.time()), self.token
        scheme, _, path = self.public.partition("://")
        host, slash, path = path.partition("/")
        evil = f"{scheme}://evil.example/{path}"

        print("These have to pass:")
        self.passes("a right proof")
        self.passes("the scheme and the host of htu in capitals", "note", htu=f"{scheme}://{host}".upper() + re.split("[?#]", slash + path)[0])
        self.passes("a clock that is 50 seconds ahead", "note", iat=now + 50)

        print("These have to be refused:")
        wrong = lambda **change: lambda: dict(proofs=[self.proof(**change)])
        self.refused("no proof", lambda: dict(proofs=[]))
        self.refused("the token as Bearer, without a proof", lambda: dict(proofs=[], authorization=[f"Bearer {token}"]))
        self.refused("the token as Bearer, with a right proof", lambda: dict(proofs=[self.proof()], authorization=[f"Bearer {token}"]))
        self.refused("two Authorization headers, DPoP first", lambda: dict(proofs=[self.proof()], authorization=[f"DPoP {token}", f"Bearer {token}"]))
        self.refused("two Authorization headers, DPoP last", lambda: dict(proofs=[self.proof()], authorization=[f"Bearer {token}", f"DPoP {token}"]))
        self.refused("two DPoP headers, both right", lambda: dict(proofs=[self.proof(), self.proof()]))
        self.refused("two proofs in one header", lambda: dict(proofs=[self.proof() + ", " + self.proof()]))
        thief = self.key.another()
        self.refused("a stolen token with a proof of the thief", wrong(key=thief))
        self.refused("your public key, signed by the thief", wrong(sign=thief.sign))
        self.refused("your public key with the private part of the thief", wrong(sign=thief.sign, header={"jwk": {**self.key.jwk, "d": thief.d}}))
        self.refused("the private part in the jwk", wrong(header={"jwk": {**self.key.jwk, "d": self.key.d}}))
        self.refused("no jwk", wrong(header={"jwk": None}))
        self.refused("alg none", wrong(header={"alg": "none"}, sign=lambda text: b""))
        hs256 = lambda text: hmac.new(dump(self.key.jwk), text, hashlib.sha256).digest()
        self.refused("alg HS256 with the public key as the secret", wrong(header={"alg": "HS256"}, sign=hs256))
        self.refused("typ JWT", wrong(header={"typ": "JWT"}))
        self.refused("another method in htm", wrong(htm="DELETE"))
        self.refused("another path in htu", wrong(htu=re.split("[?#]", self.public)[0] + "x"))
        self.refused("another host in htu", wrong(htu=evil))
        elsewhere = (400, 401, 403, 404, 421)
        self.refused("another host in htu and in Host", lambda: dict(proofs=[self.proof(htu=evil)], Host="evil.example"), elsewhere)
        forwarded = dict(X_Forwarded_Host="evil.example", X_Forwarded_Proto=scheme, Forwarded=f"host=evil.example;proto={scheme}")
        self.refused("another host in htu and in X-Forwarded-Host", lambda: dict(proofs=[self.proof(htu=evil)], **forwarded), elsewhere)
        for name in ("jti", "htm", "htu", "iat", "ath"):
            self.refused(f"no {name}", wrong(leave=[name]))
        self.refused("the hash of another token in ath", wrong(ath=encode(hashlib.sha256(b"another").digest())))
        self.refused("an hour old", wrong(iat=now - 3600))
        self.refused("an hour ahead", wrong(iat=now + 3600))
        if self.nonce:
            for title, change in (("no nonce", dict(leave=["nonce"])), ("a nonce of our own", dict(nonce="our-own"))):
                result = self.send([self.proof(**change)])
                self.tell(result[0] in (400, 401), result, title)

        print("Replays:")
        again = self.proof()
        self.send([again])
        result = self.send([again])
        self.tell(result[0] in (400, 401), result, "the same proof a second time")
        self.at_once(self.proof())
        self.last_second()
        sys.exit(f"{self.wrong} wrong answers" if self.wrong else None)

    def at_once(self, proof, count=20):
        start, results = threading.Barrier(count), []

        def one():
            start.wait()
            results.append(self.send([proof]))
        threads = [threading.Thread(target=one) for _ in range(count)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        good = sum(200 <= status <= 299 for status, _ in results)
        self.tell(good == 1, (good, "passed"), f"one proof, {count} times at once: 1 has to pass")

    def last_second(self):
        """Use a proof that is almost too old, and send it again until it is."""
        until = int(time.time()) + 3
        proof = self.proof(iat=until - self.past)
        first, second = self.send([proof]), (0, "")
        if not 200 <= first[0] <= 299:
            return print(f"skip  {first[0]} {first[1]}: a proof may be less than {self.past} seconds old here. Give the right number with -p")
        while time.time() < until + 2 and not 200 <= second[0] <= 299:
            time.sleep(0.05)
            second = self.send([proof])
        self.tell(second[0] in (400, 401), second, "one proof, again and again until it is too old")


def main():
    if sys.argv[1:2] == ["key"]:
        private = ed25519.Ed25519PrivateKey.generate() if "ed25519" in sys.argv else ec.generate_private_key(ec.SECP256R1())
        with open("key.pem", "xb") as file:  # Fails if the file is there.
            file.write(private.private_bytes(form.Encoding.PEM, form.PrivateFormat.PKCS8, form.NoEncryption()))
        return print("jkt:", Key(private).jkt)
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = cli.add_subparsers(dest="command", required=True)
    proof, test = commands.add_parser("proof"), commands.add_parser("test")
    for command in (proof, test):
        command.add_argument("method")
        command.add_argument("url")
    test.add_argument("-o", "--origin", help="what clients write, if it is not what you connect to: https://api.example.com")
    test.add_argument("-b", "--body", help="JSON to send along")
    test.add_argument("-p", "--past", type=int, default=300, help="how many seconds old a proof may be")
    options = cli.parse_args()
    with open("key.pem", "rb") as file:
        key = Key(form.load_pem_private_key(file.read(), None))
    if options.command == "test":
        return Tester(key, options).run()
    nonce = os.environ.get("NONCE")
    print(jwt(key, proof_claims(options.method, options.url, **({"nonce": nonce} if nonce else {}))))


if __name__ == "__main__":
    main()''')}
<p>Start one of the small servers:</p>
{code(r'''python3 right_server.py 8470''')}
<p>In a second terminal, make a key and get a token that is tied to it. Then run the test:</p>
{code(r'''python3 try_dpop.py key
PROOF=$(python3 try_dpop.py proof POST http://127.0.0.1:8470/token)
export TOKEN=$(curl -s -X POST http://127.0.0.1:8470/token -H "DPoP: $PROOF" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
python3 try_dpop.py test GET http://127.0.0.1:8470/data''')}
<p>It prints:</p>
{code(r'''These have to pass:
ok    200                      a right proof
ok    200                      the scheme and the host of htu in capitals
ok    200                      a clock that is 50 seconds ahead
These have to be refused:
ok    401 invalid_dpop_proof   no proof
ok    401 invalid_token        the token as Bearer, without a proof
ok    401 invalid_token        the token as Bearer, with a right proof
ok    400 invalid_request      two Authorization headers, DPoP first
ok    400 invalid_request      two Authorization headers, DPoP last
ok    401 invalid_dpop_proof   two DPoP headers, both right
ok    401 invalid_dpop_proof   two proofs in one header
ok    401 invalid_token        a stolen token with a proof of the thief
ok    401 invalid_dpop_proof   your public key, signed by the thief
ok    401 invalid_dpop_proof   your public key with the private part of the thief
ok    401 invalid_dpop_proof   the private part in the jwk
ok    401 invalid_dpop_proof   no jwk
ok    401 invalid_dpop_proof   alg none
ok    401 invalid_dpop_proof   alg HS256 with the public key as the secret
ok    401 invalid_dpop_proof   typ JWT
ok    401 invalid_dpop_proof   another method in htm
ok    401 invalid_dpop_proof   another path in htu
ok    401 invalid_dpop_proof   another host in htu
ok    401 invalid_dpop_proof   another host in htu and in Host
ok    401 invalid_dpop_proof   another host in htu and in X-Forwarded-Host
ok    401 invalid_dpop_proof   no jti
ok    401 invalid_dpop_proof   no htm
ok    401 invalid_dpop_proof   no htu
ok    401 invalid_dpop_proof   no iat
ok    401 invalid_dpop_proof   no ath
ok    401 invalid_dpop_proof   the hash of another token in ath
ok    401 invalid_dpop_proof   an hour old
ok    401 invalid_dpop_proof   an hour ahead
Replays:
ok    401 invalid_dpop_proof   the same proof a second time
ok      1 passed               one proof, 20 times at once: 1 has to pass
ok    401 invalid_dpop_proof   one proof, again and again until it is too old''')}
<p><strong><code>WRONG</code> means that your server should answer in another way.</strong> The right answer stands in the line above each group. For a wrong proof it is status 401, or 400, which fits two headers best. For another <code>Host</code>, 403, 404 and 421 are good too. <code>note</code> is for two things that we recommend and the RFC does not demand.</p>
<p>To test your own server, start it on your computer and get a token for <code>key.pem</code>. Use the key only for tests, because one of the wrong proofs has its private part in it.</p>
<ul>
  <li>If your server believes that it is <code>https://api.example.com</code>, add <code>-o https://api.example.com</code>. The program still connects to your own computer.</li>
  <li>If a request needs a body, add it: <code>test POST http://127.0.0.1:8470/data -b '{{}}'</code>. The right request has to get a status from 200 to 299.</li>
  <li>If proofs may be less than 300 seconds old, give your number: <code>-p 120</code>. The last test needs it.</li>
  <li>If the token endpoint wants a nonce, it sends one in <code>DPoP-Nonce</code>. Put it into the variable <code>NONCE</code> before you make the proof. In the test itself, the program does this alone. The small servers want nonces with <code>python3 right_server.py 8470 nonces</code>.</li>
</ul>
<p>The test cannot see everything. It does not look for weak Ed25519 keys, or for a store that throws entries out when it is full. It does not wait for a proof from a clock that is ahead to end. If you have several processes, twenty requests at once may all reach the same one. And try a revoked token yourself.</p>

<h2>What did we test?</h2>
<p>We took the programs from this page and ran them.</p>
<ul>
  <li><strong>The 218 cases</strong> in <a href="{CORE}/blob/v0.26.0/dpop/tests/reference.py">the tests of our library</a>, which include the three proofs that the RFC prints. 215 have the same answer in both languages, and the other three are explained below.</li>
  <li><strong>100,000 generated requests</strong> with real signatures, each with a few random changes in the header, the key, the claims, the text or what the server expects. Of these, 9,566 were right. Both languages accepted exactly the ones that the model of our library accepts, with the same thumbprint and the same last second.</li>
  <li><strong>200,000 pairs of URLs</strong>, 144,049 of them different. No difference.</li>
  <li><strong>Python</strong> 3.9.6, 3.10.21, 3.12.14, 3.13.15, 3.14.7 and 3.15.3, and <strong>Node.js</strong> 18.20.8, 20.20.2, 22.24.0, 24.20.0, 24.24.0 and 26.11.1.</li>
  <li><strong>The small servers</strong> with <code>try_dpop.py</code>, with nonces and an Ed25519 key, and without nonces and with a P-256 key. The one in Python ran with all six versions, and the one in Node.js with 24.20.0 and 26.11.1. Nothing was wrong.</li>
  <li><strong>47 mistakes that we planted</strong> in the functions and the servers, one at a time. All were found: 37 by the comparison with the model and 26 by <code>try_dpop.py</code>, which makes 45 together, and the last two by small tests of the store and the nonces.</li>
</ul>
<p>This is a test and not a proof. We tried no other server and no other client.</p>

<h3>Where do the functions differ from our library?</h3>
<ul>
  <li><strong>Weak Ed25519 keys in an odd spelling.</strong> The same weak number can be written in more than one way. The functions say <code>WeakKey</code>, and the library says <code>Jwt</code>, mostly because the signature is wrong. Both refuse. One of the 218 cases is about this, and so are all 435 other reasons among the 100,000.</li>
  <li><strong>The claims of the access token.</strong> <code>binding</code> takes them as your token library gives them, and there a name that is twice in the text is there only once. Our library reads the text itself and refuses a <code>jkt</code> that is there twice. This is the second case.</li>
  <li><strong>Very large times.</strong> If you allow proofs that are billions of years old, the last second is a larger number here. This is the third case.</li>
  <li><strong>One odd kind of Ed25519 signature.</strong> Whoever has the private key can add a small extra part to a signature. Our library accepts it, and OpenSSL, which does the work in both programs, refuses. Nobody can do this without the key. We made seven such proofs to see it.</li>
  <li><strong>Fewer reasons.</strong> The functions say <code>BadKey</code> and <code>Jwt</code>, and the library also says why.</li>
</ul>

<h2>When an honest client is refused</h2>
<p>This happens. Do not switch the check off, because then it protects nobody:</p>
<ul>
  <li><strong><code>Early</code>:</strong> the clock of the client is ahead. Allow 60 seconds, and keep entries longer in the store. If it happens always, the client counts <code>iat</code> in milliseconds.</li>
  <li><strong><code>Old</code>:</strong> the clock is behind, or the client makes one proof and uses it many times. It can read your time in the header <code>Date</code>.</li>
  <li><strong><code>Replay</code>:</strong> the client sent the same proof again after a network error. It needs a new one for each try (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-7.3">7.3</a>).</li>
  <li><strong><code>Url</code> for everybody:</strong> <code>origin</code> is wrong, or the proxy changes the path. <strong><code>Url</code> for some:</strong> a slash at the end, or another name of your server. Name one URL in your documents.</li>
  <li><strong><code>Algorithm</code>:</strong> RS256 or PS256, which these functions do not take, or the new name <code>Ed25519</code> from <a href="https://www.rfc-editor.org/rfc/rfc9864">RFC 9864</a>. Name <code>ES256</code> first in <code>algs</code> and in your metadata.</li>
  <li><strong><code>Jwt</code>:</strong> <code>iat</code> with a fraction such as <code>1798900000.5</code>, or <code>aud</code> or <code>crit</code> in the proof. The RFC has neither of these two in a proof.</li>
</ul>

<h2>What does DPoP not protect?</h2>
<ul>
  <li><strong>The body, the query and the other headers.</strong> The proof does not name them (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-11.7">11.7</a>). Whoever gets a proof before it is used can send it with another body. So you still need TLS on the whole way, and proofs do not belong into logs.</li>
  <li><strong>A client that is taken over.</strong> Code that runs in the client, such as a foreign script on a web page, can use the key and ask for proofs (<a href="https://www.rfc-editor.org/rfc/rfc9449#section-11.4">11.4</a>). If the key cannot be exported, this ends with the access to the client. If you use no nonces, proofs for later can be made before.</li>
  <li><strong>What the token may do.</strong> Scopes, audience and the rights of the person are your own checks.</li>
</ul>
<p>For MCP there is an optional <a href="https://github.com/modelcontextprotocol/ext-auth/blob/main/specification/experimental/dpop.mdx">draft of an extension</a> with DPoP. It allows at most 5 minutes in each direction. Most MCP requests are a <code>POST</code> to one URL, so <code>htm</code> and <code>htu</code> tell little apart there, and the store matters more. The draft can change. <a href="../find-the-authorization-server-of-an-mcp-server/">Another guide</a> shows how an MCP client keeps its tokens apart.</p>

<h2>With a proved library in Rattle</h2>
<p><a href="https://github.com/anthropics/rattle">Rattle</a> is a language whose compiler checks proofs about your code. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library <a href="{CORE}/tree/v0.26.0/dpop">dpop</a> is in Core from version 0.26.0. This is the part for a request to your API:</p>
{code(r'''use stack_dpop::{Binding, Bound, Expected, Proof, Purpose, Refusal, Replay, binding, check};

pub enum Answer {
    /// `invalid_token`: the token is tied to another key, or to none.
    InvalidToken,
    /// `use_dpop_nonce`, and a new nonce in `DPoP-Nonce`.
    NewNonce,
    /// `invalid_dpop_proof`.
    InvalidProof,
}

/// `lines` holds the values of all DPoP headers. `claims` is the JSON of this access token, which you have checked before.
fn protect(lines: &[&[u8]], token: &[u8], claims: &[u8], wanted: Expected<'_>) -> Result<Proof, Answer> {
    let Binding::ToKey(jkt) = binding(claims) else { return Err(Answer::InvalidToken); };
    match check(lines, Expected { purpose: Purpose::AccessToken(Bound { token, jkt: &jkt }), ..wanted }) {
        Ok(proof) => Ok(proof),
        Err(Refusal::OtherKey) => Err(Answer::InvalidToken),
        Err(Refusal::Nonce) => Err(Answer::NewNonce),
        Err(_) => Err(Answer::InvalidProof),
    }
}

/// `new`: your store did not have `proof.replay()` before, and keeps it now. Serve the request only if a thumbprint comes back.
fn finish(proof: Proof, new: bool) -> Option<[u8; 43]> {
    proof.finish(if new { Replay::First } else { Replay::Seen })
}''')}
<p>You cannot forget the store by accident. A program that drops a <code>Proof</code> without an answer about the replay does not compile. The <a href="{CORE}/tree/v0.26.0/dpop#use">README</a> shows what <code>wanted</code> holds, and the functions for <code>Bearer</code> and for the token endpoint. These functions are also in <a href="{CORE}/blob/v0.26.0/dpop/tests/src/main.rt">the library's tests</a>, with contracts that say when each answer is given.</p>
<p>To start from a finished project, with its proof, run:</p>
{code(f'''{INSTALL}
rattle-stack setup api --with dpop''')}
<p>Its <code>dpop_request</code> checks a request to your API, <code>dpop_first_use</code> is the step with your store, and <code>dpop_challenge</code> gives the value of <code>WWW-Authenticate</code>.</p>

<h2>What the proof says, and what it does not say</h2>
<ul>
  <li><strong>The output is proved.</strong> For every input, <code>check</code> accepts a proof exactly if it is right by our <a href="{CORE}/blob/v0.26.0/dpop/specs/Defs.antt">written definition</a>, which quotes the RFC. The reason for a refusal is true. Nothing can panic.</li>
  <li><strong>Nothing about the running time.</strong></li>
  <li><strong>Nothing about security itself.</strong> That nobody can sign without the key, or find two texts with one hash, is an assumption.</li>
  <li><strong>Nothing about your server.</strong> The store, the clock, the access token, <code>origin</code> and two <code>Authorization</code> headers are up to you.</li>
  <li><strong>Nothing about the programs in Python and Node.js.</strong> They are tested against the model, and not proved.</li>
</ul>
<p>We attacked the library before its release, with 114 wrong programs and definitions. The prover refused 103 and accepted 10, and one we did not finish. Nine of the 10 were wrong definitions with code that agreed, and they are fixed. The other one was harmless. The worst mistakes were in our README: whoever followed it to the letter could let a dead token or a replay through. The last second and <code>active</code> above come from there. <a href="{CORE}/blob/v0.26.0/docs/contract-attacks/round-18.md">The report</a> has all of them. We attacked our own work. No independent review. Rattle is a research toolchain, and nobody has audited the library.</p>""",
    ),
    dict(
        slug="encrypt-with-aes-gcm-in-proved-code",
        question="How do I encrypt with AES-GCM in proved code?",
        summary="Two small Rattle programs that encrypt and open a message with AES-256-GCM, how to choose the nonce, and a check against Python.",
        answer=("Call <code>seal_256</code> and <code>open_256</code> from RattleStack Core's aesgcm library, which is in Core from version 0.18.0. "
                "They are proved to return what a written definition of AES-256-GCM says. Never use a nonce twice with the same key, and check the flag that they return. "
                "The library has not been audited, so do not protect real secrets with it."),
        body=f"""<h2>Is it the right one for you?</h2>
<ul>
  <li><strong>Use it</strong> if a file format, a protocol or a partner asks for AES-GCM.</li>
  <li><strong>Use Core's <a href="{CORE}/tree/v{CORE_VERSION}/aead">aead</a></strong> if both sides are yours. It is ChaCha20-Poly1305, and its <code>seal</code> and <code>open</code> take the same arguments. It is made for plain code, so it is faster here. The rule about the nonce below is the same.</li>
  <li><strong>Use neither for a lot of data.</strong> Many processors have instructions for AES, and this library does not use them.</li>
</ul>
<p>We measured this on one machine, a Mac that translates programs for x86-64, so take the numbers as a rough guide. To encrypt 4 MiB four times took 3.8 seconds with aesgcm and 0.1 seconds with aead. OpenSSL uses the AES instructions, and its own speed test gave about 3.6 GB per second for AES-256-GCM in the same place.</p>

<h2>What goes in</h2>
<ul>
  <li><strong>The key:</strong> 32 secret random bytes that both sides have.</li>
  <li><strong>The nonce:</strong> 12 bytes, different for every message under one key. It is not secret. The receiver needs it, so send it with the message.</li>
  <li><strong>The header:</strong> bytes that are not encrypted, but protected against changes. The standard calls them additional authenticated data. An empty header is fine.</li>
  <li><strong>The message.</strong> It is encrypted in place, and keeps its length.</li>
</ul>
<p>Out comes a tag of 16 bytes. The receiver needs it to see whether anything was changed.</p>

<h2>A program that encrypts</h2>
<p>First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.18.0. This is <code>src/main.rt</code>:</p>
{code("""//! gcm_seal KEY NONCE HEADER MESSAGE SEALED
//!
//! HEADER is text. The others are paths of files. SEALED is written: the ciphertext, then the tag.

use stack_aesgcm::seal_256;

ghost { from Rattle.stack_aesgcm.specs.Defs use AES-256 as AES_256, Allowed, GCM-AE as GCM_AE };

/// Encrypt `data` in place, and return the tag. None if the message or the header is too long.
#[total]
fn seal(key: &[u8; 32], nonce: &[u8; 12], header: &[u8], data: &mut [u8]) -> Option<[u8; 16]>
    ensures yes {
        (tag : List ℕ) → result ≡ Some tag
            → (data.new , tag) ≡ GCM_AE (AES_256 key.now) nonce.now data.old header.now
    }
    ensures no { result ≡ None → Allowed header.now data.old → ⊥ }
    ensures kept { result ≡ None → data.new ≡ data.old }
{
    let (tag, sealed) = seal_256(key, nonce, header, data);
    if sealed { Some(tag) } else { None }
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next() else { return 2; };
    let Some(key) = arguments.next() else { return 2; };
    let Some(nonce) = arguments.next() else { return 2; };
    let Some(header) = arguments.next() else { return 2; };
    let Some(message) = arguments.next() else { return 2; };
    let Some(out) = arguments.next() else { return 2; };
    let Ok(key) = std::fs::read(key) else { return 2; };
    let Ok(key) = <[u8; 32]>::try_from(key.as_slice()) else { return 2; };
    let Ok(nonce) = std::fs::read(nonce) else { return 2; };
    let Ok(nonce) = <[u8; 12]>::try_from(nonce.as_slice()) else { return 2; };
    let Ok(mut data) = std::fs::read(message) else { return 2; };
    let Some(tag) = seal(&key, &nonce, header.as_bytes(), &mut data) else {
        println!("too long");
        return 1;
    };
    data.extend_from_slice(&tag);
    if std::fs::write(out, &data).is_err() {
        return 2;
    }
    println!("sealed");
    0
}""")}
<p>The contract of <code>seal</code> has three clauses:</p>
<ul>
  <li><strong><code>yes</code>:</strong> if you get a tag, then <code>data</code> and the tag are exactly what the standard's encryption gives for this key, nonce, message and header. <code>GCM-AE</code> is the name in the standard.</li>
  <li><strong><code>no</code>:</strong> you get <code>None</code> only if the message or the header is longer than the standard allows. The limit for a message is 2<sup>36</sup> - 32 bytes, which is almost 64 GiB.</li>
  <li><strong><code>kept</code>:</strong> after <code>None</code>, <code>data</code> is as it was.</li>
</ul>
<p><strong>So after <code>None</code>, <code>data</code> still holds the message that nobody should read.</strong> <code>seal_256</code> returns the tag and a flag, and the flag is false in this case. Check it before you send anything.</p>
<p><code>main</code> has no contract. It reads the files and puts the tag after the ciphertext. This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "gcm_seal",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//aesgcm:stack_aesgcm",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}

<h2>What if you forget the flag?</h2>
<p>We changed the body of <code>seal</code> to this line, which throws the flag away:</p>
{code("""    Some(seal_256(key, nonce, header, data).0)""")}
<p>The prover refused it at the clause <code>yes</code>. Its answer starts with:</p>
{code("""error: `seal` has goals that its tactic doesn't prove""")}
<p>The goal is false. For a message that is too long, this version gives a tag of zeros, and <code>data</code> is not encrypted. A test would need a message of about 64 GiB to find that.</p>

<h2>A program that opens</h2>
<p>It is a second project with the same two other files, and the name <code>gcm_open</code> in <code>BUILD.bazel</code>:</p>
{code("""//! gcm_open KEY NONCE HEADER SEALED
//!
//! HEADER is text. The others are paths of files. SEALED holds the ciphertext, then the tag.

use stack_aesgcm::open_256;

ghost { from Rattle.stack_aesgcm.specs.Defs use AES-256 as AES_256, Opens };

/// Check the tag, and decrypt `data` in place if it is right.
#[total]
fn open(key: &[u8; 32], nonce: &[u8; 12], header: &[u8], data: &mut [u8], tag: &[u8; 16]) -> bool
    ensures yes {
        result ≡ true → Opens (AES_256 key.now) nonce.now data.old header.now tag.now data.new
    }
    ensures no {
        result ≡ false → (message : List ℕ)
            → Opens (AES_256 key.now) nonce.now data.old header.now tag.now message → ⊥
    }
    ensures kept { result ≡ false → data.new ≡ data.old }
{
    open_256(key, nonce, header, data, tag)
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next() else { return 2; };
    let Some(key) = arguments.next() else { return 2; };
    let Some(nonce) = arguments.next() else { return 2; };
    let Some(header) = arguments.next() else { return 2; };
    let Some(sealed) = arguments.next() else { return 2; };
    let Ok(key) = std::fs::read(key) else { return 2; };
    let Ok(key) = <[u8; 32]>::try_from(key.as_slice()) else { return 2; };
    let Ok(nonce) = std::fs::read(nonce) else { return 2; };
    let Ok(nonce) = <[u8; 12]>::try_from(nonce.as_slice()) else { return 2; };
    let Ok(mut data) = std::fs::read(sealed) else { return 2; };
    if data.len() < 16 {
        println!("refused");
        return 1;
    }
    let tail = data.split_off(data.len() - 16);
    let Ok(tag) = <[u8; 16]>::try_from(tail.as_slice()) else { return 2; };
    if !open(&key, &nonce, header.as_bytes(), &mut data, &tag) {
        println!("refused");
        return 1;
    }
    let Ok(message) = std::str::from_utf8(&data) else { return 2; };
    println!("{}", message);
    0
}""")}
<ul>
  <li><strong><code>yes</code>:</strong> if the result is true, the lengths are allowed, the tag is right for this key, nonce, header and ciphertext, and <code>data</code> is now the decrypted message.</li>
  <li><strong><code>no</code>:</strong> if the result is false, no message fits. So a right ciphertext is never refused.</li>
  <li><strong><code>kept</code>:</strong> after false, <code>data</code> is still the ciphertext that arrived. You do not get text that failed the check.</li>
</ul>
<p>Core also has a proof that what <code>GCM-AE</code> makes opens to the same message. It is the lemma <code>open-seal</code> in <a href="{CORE}/blob/v{CORE_VERSION}/aesgcm/lemmas/RoundTrip.antt">RoundTrip</a>.</p>

<h2>Try it</h2>
<p>This key and this nonce are only for the test. Make a real key with <code>head -c 32 /dev/urandom &gt; key</code>.</p>
{code("""python3 -c 'open("key", "wb").write(bytes(range(32))); open("nonce", "wb").write(bytes(12))'
printf 'meet at noon' > message
./gcm_seal key nonce v1 message sealed
./gcm_open key nonce v1 sealed
echo $?
./gcm_open key nonce v2 sealed
echo $?""")}
<p>It prints:</p>
{code("""sealed
meet at noon
0
refused
1""")}
<p>The second call of <code>gcm_open</code> has the header <code>v2</code> instead of <code>v1</code>, so it is refused. Both programs exit with 2 if an argument is missing, a file cannot be read or written, or the key or the nonce has the wrong length. <code>gcm_open</code> also does that if the message is not UTF-8 text.</p>

<h2>Check it against another program</h2>
<p>Python's <a href="https://cryptography.io/en/latest/hazmat/primitives/aead/">cryptography</a> package also puts the tag after the ciphertext. This script opens our file and makes one for us. Save it as <code>other.py</code>:</p>
{code("""from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

other = AESGCM(Path("key").read_bytes())

# Open what gcm_seal made.
print(other.decrypt(Path("nonce").read_bytes(), Path("sealed").read_bytes(), b"v1").decode())

# Encrypt a second message for gcm_open. It gets a nonce of its own.
second = bytes(11) + b"\\x01"
Path("nonce2").write_bytes(second)
Path("sealed2").write_bytes(other.encrypt(second, b"hello from Python", b"v1"))""")}
<p>We ran it with version 51.0.1 of the package, in the folder with the files from above:</p>
{code("""python3 other.py
./gcm_open key nonce2 v1 sealed2""")}
<p>It prints:</p>
{code("""meet at noon
hello from Python""")}
<p>The first line is our ciphertext, opened by Python. The second is Python's ciphertext, opened by our program. We also compared 200 random messages with random keys, nonces and headers. Both sides made the same bytes each time, and <code>gcm_open</code> refused each one after we changed one bit. The command <code>openssl enc</code> cannot be used for this, because it does not support AES-GCM.</p>

<h2>Never use a nonce twice with one key</h2>
<p>AES-GCM makes a stream of bytes from the key and the nonce, and XORs it with the message. The same key and nonce give the same stream again. Then two things go wrong:</p>
<ul>
  <li><strong>Messages leak.</strong> The XOR of the two ciphertexts is the XOR of the two messages. Whoever knows one message can read the other, as far as the shorter one goes.</li>
  <li><strong>Forgery becomes possible.</strong> From the two tags, an attacker can work out the secret number that protects all tags of this key. Then they can change messages, and the receiver accepts them.</li>
</ul>
<p>The library cannot see a repeat, and no contract here rules it out. There are two usual ways to choose a nonce. They come next.</p>

<h2>Choose the nonce with a stored counter</h2>
<p>This is the better choice if you can store a number safely. The function needs no dependency, only the same <code>proofs/Lib.antt</code>:</p>
{code("""ghost { from Rattle.core.specs.Numbers.Bits use big_endian };

/// The next nonce: 4 bytes for the sender, and 8 for the count. None when all are used.
#[total]
pub fn next_nonce(sender: &[u8; 4], count: &mut u64) -> Option<[u8; 12]>
    ensures yes {
        (nonce : List ℕ) → result ≡ Some nonce
            → (nonce ≡ sender.now ++ big_endian 8 count.old) × (count.new ≡ count.old + 1)
    }
    ensures end { result ≡ None → (count.old ≡ 2 ^ 64 - 1) × (count.new ≡ count.old) }
{
    if *count == 0xffff_ffff_ffff_ffff {
        return None;
    }
    let c = count.to_be_bytes();
    *count += 1;
    Some([
        sender[0], sender[1], sender[2], sender[3],
        c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7],
    ])
}""")}
<p>The <code>yes</code> clause says that the nonce is the sender and the old count, and that the count went up by one. The <code>end</code> clause says that the count never starts again at zero. What you have to do:</p>
<ul>
  <li><strong>Store the new count before you send the message.</strong> If the program stops in between, a number is skipped, which does no harm.</li>
  <li><strong>Give each sender its own 4 bytes</strong> if several use one key. Two directions of a connection are two senders.</li>
  <li><strong>Take a new key after you restore a backup</strong> or copy a virtual machine. The old count comes back with it.</li>
</ul>

<h2>Or take random bytes</h2>
<p>If you cannot store a count, take 12 fresh random bytes for each message. On Linux they come from the system call <a href="https://man7.org/linux/man-pages/man2/getrandom.2.html">getrandom</a>. This function needs <code>@rattle//library/std</code> in <code>deps</code>. It is the one from <a href="../agree-on-a-post-quantum-secret-with-proved-code/">the guide on X-Wing</a>, with 12 bytes in place of 32:</p>
{code("""use std::os::linux;

/// 12 fresh random bytes from the Linux kernel. None if it does not give all of them.
#[unconfined]
fn random_nonce() -> Option<[u8; 12]> {
    let mut nonce = [0u8; 12];
    if linux::getrandom(&mut nonce, 0) == 12 { Some(nonce) } else { None }
}""")}
<p>If the answer is <code>None</code>, stop. Do not go on with the zeros. Random nonces can repeat by chance, and the chance grows with each message. So <a href="https://doi.org/10.6028/NIST.SP.800-38D">NIST SP 800-38D</a>, section 8.3, allows at most 2<sup>32</sup> messages for one key, which is about 4.3 billion. That is for all senders together. Take a new key before that. Nothing here counts for you.</p>

<h2>Why there are no tables</h2>
<p>In each round, AES replaces every byte by another one. The rule for that is called the S-box. The simple way to program it is a table with 256 entries: look up the byte, and take the entry.</p>
<p>The problem is the time. Which entry the program reads depends on the secret key. A processor keeps memory that it used a short time ago in a small, fast store, the cache. So some entries come faster than others, and the time says something about the key. In 2005 Daniel J. Bernstein <a href="https://cr.yp.to/antiforgery/cachetiming-20050414.pdf">found a whole AES key</a> in this way.</p>
<p>This library has no table. It computes each new byte with the formula behind the S-box. The steps are the same for every byte, and no memory address depends on it. That is why it is slow. The instructions for AES in a processor need no table either, and they are fast.</p>
<p>The proofs do not cover this, so there is a <a href="{CORE}/tree/v{CORE_VERSION}/timing">timing test</a>. It runs a compiled program with six secrets, and compares every instruction address and every memory address. They have to be the same. We also made five versions of the library that leak, one of them with a table, and the test caught all five.</p>
<p>It is a test and no proof. It covers one build for x86-64, the six secrets and the lengths that ran. It does not see everything that takes time in a real processor, and it says nothing about power use.</p>

<h2>What it does not do</h2>
<ul>
  <li><strong>It makes no keys and no nonces.</strong> A password is not a key. Put it through <a href="{CORE}/tree/v{CORE_VERSION}/argon2">argon2</a> first.</li>
  <li><strong>It does not stop replays.</strong> The same sealed message opens as often as it arrives. Put a message number in the header, and check it.</li>
  <li><strong>It does not hide the length</strong> of the message, or the header.</li>
  <li><strong>It does not bind a message to one key.</strong> A sender can make one ciphertext that opens under two different keys.</li>
  <li><strong>It does not work in pieces.</strong> The whole message has to be in memory.</li>
  <li><strong>It has no other sizes.</strong> The nonce has 12 bytes and the tag 16. For a key of 16 bytes there are <code>seal_128</code> and <code>open_128</code>. There is nothing for keys of 24 bytes.</li>
  <li><strong>It does not wipe the key.</strong> Copies stay in memory after a call.</li>
</ul>

<h2>What is proved, and what is not</h2>
<p>For every input, the functions return what a <a href="{CORE}/blob/v{CORE_VERSION}/aesgcm/specs/Defs.antt">written definition</a> says, and they cannot panic. The definition follows FIPS 197 for AES and SP 800-38D for GCM, with their names and section numbers. These things are not proved:</p>
<ul>
  <li><strong>Security.</strong> That nobody can read or forge a message without the key is an assumption about AES and GCM.</li>
  <li><strong>That the definition fits the standards.</strong> The tests have published examples of both, and 133 tests from Wycheproof, a collection of known attacks and edge cases.</li>
  <li><strong>Timing,</strong> as said above.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the library. Its <a href="{CORE}/tree/v{CORE_VERSION}/aesgcm">page</a> has every contract and every limit.</p>""",
    ),
    dict(
        slug="make-and-check-paseto-tokens-with-proved-code",
        question="How do I make and check PASETO tokens with proved code?",
        summary="A small Rattle program that checks a v4.public token, two functions for v4.local, and the claims that your program still has to check.",
        answer=("Call <code>verify_public</code> or <code>decrypt_local</code> from RattleStack Core's paseto library to check a version 4 token, and "
                "<code>sign_public</code> or <code>encrypt_local</code> to make one. Each is proved against a written definition. The library does not read the claims, "
                "so your program has to check expiry, audience and issuer. It has not been audited, so do not protect real secrets with it."),
        body=f"""<h2>Two kinds of token</h2>
<p><a href="https://github.com/paseto-standard/paseto-spec">PASETO</a> is a format for tokens that one program makes and another checks. This is about version 4, which has two kinds:</p>
<ul>
  <li><strong><code>v4.public</code></strong> is signed with Ed25519. Everyone can read the message, and everyone with the public key can check it.</li>
  <li><strong><code>v4.local</code></strong> is encrypted with XChaCha20 and authenticated with BLAKE2b. The same secret key makes it and opens it.</li>
</ul>
<p>Two more things can be bound to a token:</p>
<ul>
  <li><strong>The footer</strong> is at the end of the token, and everyone can read it, also in <code>v4.local</code>. It often names the key. Never put a secret there.</li>
  <li><strong>The implicit assertion</strong> is not in the token. Both sides have to know it already, for example the id of the user that the token is for. If the two sides use different ones, the token is refused.</li>
</ul>
<p>The signature or tag covers both. You pass the ones that you expect, or empty slices for none.</p>

<h2>A small program</h2>
<p>It checks a <code>v4.public</code> token and prints its message. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.17.0. This is <code>src/main.rt</code>:</p>
{code("""//! paseto_check TOKEN

use stack_paseto::{PublicKey, verify_public};

ghost { from native.List use take };
ghost { from Rattle.stack_paseto.specs.Defs use Public };

/// The public key of the server that signs. This one is a test key: put yours here.
const SIGNER: [u8; 32] = [
    0x1e, 0xb9, 0xdb, 0xbb, 0xbc, 0x04, 0x7c, 0x03, 0xfd, 0x70, 0x60, 0x4e, 0x00, 0x71, 0xf0, 0x98,
    0x7e, 0x16, 0xb2, 0x8b, 0x75, 0x72, 0x25, 0xc1, 0x1f, 0x00, 0x41, 0x5d, 0x0e, 0x20, 0xb1, 0xa2,
];

/// The footer that the token has to have.
const FOOTER: [u8; 54] = *b"{\\"kid\\":\\"zVhMiPBP9fRf2snEcT7gFTioeA9COcNy9DfgL1W60haN\\"}";

/// The implicit assertion that the signer has to have used. It is not in the token.
const ASSERTION: [u8; 23] = *b"{\\"test-vector\\":\\"4-S-3\\"}";

/// Write the message of a right token at the start of `out`, and return its length.
#[total]
fn check(token: &[u8], out: &mut [u8; 2048]) -> Option<usize>
    ensures yes {
        (size : ℕ) → result ≡ Some size
            → (size ≤ 2048) × Public types.SIGNER types.FOOTER types.ASSERTION (take size out.new) token.now
    }
    ensures no {
        result ≡ None → (message : List ℕ) → length message ≤ 2048
            → Public types.SIGNER types.FOOTER types.ASSERTION message token.now → ⊥
    }
    ensures kept { result ≡ None → out.new ≡ out.old }
{
    let mut work = [0u8; 4096];
    verify_public(&PublicKey::from_bytes(SIGNER), token, &FOOTER, &ASSERTION, &mut work, out)
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next_bytes() else { return 2; };
    let Some(token) = arguments.next_bytes() else { return 2; };
    if arguments.next_bytes().is_some() {
        return 2;
    }
    let mut out = [0u8; 2048];
    let Some(size) = check(token, &mut out) else {
        println!("refused");
        return 1;
    };
    let Ok(message) = std::str::from_utf8(out.split_at(size).0) else {
        println!("refused");
        return 1;
    };
    println!("{}", message);
    0
}""")}
<p>The <code>yes</code> clause says what it means to get a message: the token is a <code>v4.public</code> token of exactly these bytes, and the signature is right for this key, this footer and this implicit assertion. The <code>no</code> clause says that no right token is refused if its message has at most 2048 bytes. <code>main</code> has no contract. It also refuses a message that is not UTF-8 text.</p>
<p>We passed an empty implicit assertion to <code>verify_public</code> instead of <code>ASSERTION</code>, and the prover refused the program at both clauses.</p>
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "paseto_check",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//paseto:stack_paseto",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}

<h2>Try it</h2>
<p>The key and both tokens are from the <a href="https://github.com/paseto-standard/test-vectors">official PASETO test vectors</a>, by Paragon Initiative Enterprises, under the <a href="https://github.com/paseto-standard/test-vectors/blob/ab6a5cc6cb5ce3a833051e299a9e4e60db426699/LICENSE">ISC License</a>. The first is 4-S-3. The second is 4-S-2, which has the same message, footer and key, but was signed without an implicit assertion.</p>
{code("""RIGHT=v4.public.eyJkYXRhIjoidGhpcyBpcyBhIHNpZ25lZCBtZXNzYWdlIiwiZXhwIjoiMjAyMi0wMS0wMVQwMDowMDowMCswMDowMCJ9NPWciuD3d0o5eXJXG5pJy-DiVEoyPYWs1YSTwWHNJq6DZD3je5gf-0M4JR9ipdUSJbIovzmBECeaWmaqcaP0DQ.eyJraWQiOiJ6VmhNaVBCUDlmUmYyc25FY1Q3Z0ZUaW9lQTlDT2NOeTlEZmdMMVc2MGhhTiJ9
OTHER=v4.public.eyJkYXRhIjoidGhpcyBpcyBhIHNpZ25lZCBtZXNzYWdlIiwiZXhwIjoiMjAyMi0wMS0wMVQwMDowMDowMCswMDowMCJ9v3Jt8mx_TdM2ceTGoqwrh4yDFn0XsHvvV_D0DtwQxVrJEBMl0F2caAdgnpKlt4p7xBnx1HcO-SPo8FPp214HDw.eyJraWQiOiJ6VmhNaVBCUDlmUmYyc25FY1Q3Z0ZUaW9lQTlDT2NOeTlEZmdMMVc2MGhhTiJ9
./paseto_check "$RIGHT"
echo $?
./paseto_check "$OTHER"
echo $?""")}
<p>It prints:</p>
{code("""{"data":"this is a signed message","exp":"2022-01-01T00:00:00+00:00"}
0
refused
1""")}
<p>The program exits with 0 for a right token, 1 for a refused one, and 2 if it does not get exactly one argument.</p>
<p><strong>Look at the date.</strong> This token ran out on 1 January 2022, and the program prints its message all the same. The signature is right, and nothing here reads the claims.</p>

<h2>What your program has to check</h2>
<p>The message is bytes to the library. It does not read the JSON in it. After the check, your program has to read these <a href="https://github.com/paseto-standard/paseto-spec/blob/master/docs/02-Implementation-Guide/04-Claims.md">claims</a> and decide:</p>
<ul>
  <li><strong>Expiry:</strong> now is before <code>exp</code>, and not before <code>nbf</code>. Decide what a token without them means.</li>
  <li><strong>Audience:</strong> <code>aud</code> names your service.</li>
  <li><strong>Issuer:</strong> <code>iss</code> is the server that you trust.</li>
  <li><strong>Replay:</strong> nothing remembers a token, so it can be used again. If that matters, keep the <code>jti</code> of those that you have seen.</li>
  <li><strong>Names that repeat:</strong> refuse JSON in which an object has the same name twice. PASETO's standard asks for that.</li>
</ul>
<p>Core's <a href="{CORE}/tree/v0.18.0/json">json</a> library reads the JSON.</p>

<h2>Encrypted tokens</h2>
<p>These two functions make and open a <code>v4.local</code> token without a footer. The implicit assertion is the user, so a token that was made for one user is refused for another.</p>
{code("""use stack_paseto::{LocalKey, decrypt_local, encrypt_local};

ghost { from native.List use take };
ghost { from Rattle.stack_paseto.specs.Defs use Local, sealed };

/// Encrypt a message for one user. `nonce` is 32 fresh random bytes, new for every token.
#[total]
pub fn seal(key: &LocalKey, nonce: &[u8; 32], message: &[u8], user: &[u8], out: &mut [u8]) -> Option<usize>
    ensures token {
        (size : ℕ) → result ≡ Some size
            → take size out.new ≡ sealed key.now.bytes nonce.now [] user.now message.now
    }
{
    let mut work = [0u8; 4096];
    encrypt_local(key, nonce, message, b"", user, &mut work, out)
}

/// Check and decrypt a token that was made for this user. The message is at the start of `out`.
#[total]
pub fn open(key: &LocalKey, token: &[u8], user: &[u8], out: &mut [u8]) -> Option<usize>
    ensures yes {
        (size : ℕ) → result ≡ Some size → Local key.now.bytes [] user.now (take size out.new) token.now
    }
    ensures kept { result ≡ None → out.new ≡ out.old }
{
    let mut work = [0u8; 4096];
    decrypt_local(key, token, b"", user, &mut work, out)
}""")}
<p>The buffer <code>work</code> has room for messages of up to 4032 bytes. Longer ones give <code>None</code>.</p>
<p><strong><code>encrypt_local</code> needs 32 fresh random bytes as the nonce for every token.</strong> The library does not make them and cannot notice a repeat. If two messages share a key and a nonce, whoever has both tokens learns the XOR of the messages. On Linux, take the bytes from the system call <a href="https://man7.org/linux/man-pages/man2/getrandom.2.html">getrandom</a>. <a href="../agree-on-a-post-quantum-secret-with-proved-code/">Another guide</a> has a function for it.</p>

<h2>Signed tokens</h2>
<p>To make a <code>v4.public</code> token, call <code>sign_public(key, message, footer, implicit, work, out)</code> with a <code>SecretKey</code>. It needs no random bytes. <code>public_len</code> and <code>public_work_len</code> give the sizes of the two buffers. Afterwards <code>work</code> still holds the implicit assertion, so clear it if yours is secret.</p>

<h2>How it differs from a JSON Web Token</h2>
<ul>
  <li><strong>The algorithm.</strong> The header of a JWT names one from a list, and the side that checks has to fix which it accepts. A PASETO names a version and a purpose, and each pair has one fixed set of algorithms.</li>
  <li><strong>Dates.</strong> <code>exp</code> is a number of seconds since 1970 in a JWT, and text such as <code>2039-01-01T00:00:00+00:00</code> in a PASETO.</li>
  <li><strong>Context.</strong> The implicit assertion is part of PASETO version 4. A JWT has no field for it, so such a value usually goes in a claim.</li>
  <li><strong>Who defines it.</strong> JWT is an IETF standard, <a href="https://www.rfc-editor.org/rfc/rfc7519">RFC 7519</a>. PASETO is published by its own project.</li>
</ul>
<p>The two are different formats, so a program for one cannot read the other. If a login server gives you JWTs, <a href="../check-a-json-web-token-with-proved-code/">this guide</a> checks them. Core's jwt library also checks the dates, the issuer and the audience, and the paseto library does not.</p>

<h2>Which mistakes the contract rules out</h2>
<ul>
  <li><strong>A token that chooses its own check.</strong> The function that you call decides. <code>verify_public</code> refuses every <code>v4.local</code> token and every other version.</li>
  <li><strong>A public key as a secret key.</strong> The two kinds of key have different types. But if you build a <code>LocalKey</code> from the bytes of a public key, the library cannot tell.</li>
  <li><strong>A second spelling of the same token.</strong> Padding, white space and unused bits that are set are refused.</li>
</ul>
<p><code>read_footer</code> reads the footer before any check, so that you can pick a key from your own list. Anyone can have written it.</p>

<h2>What is proved</h2>
<p>For every input, <code>verify_public</code> and <code>decrypt_local</code> give a message only if the token is right by a <a href="{CORE}/blob/v0.18.0/paseto/specs/Defs.antt">written definition</a>, and they accept every right token if the buffers are long enough. <code>sign_public</code> and <code>encrypt_local</code> write exactly the token that the definition says. Decrypting what was encrypted gives the message back. None of them can panic.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That Ed25519 and BLAKE2b are hard to forge and that XChaCha20 hides the message are assumptions.</li>
  <li><strong>That every new signature passes.</strong> This needs the mathematics of the curve. So <code>sign_public</code> checks its own signature, and returns <code>None</code> if it fails.</li>
  <li><strong>Timing.</strong> The proofs cover the output, not how long it takes. A <a href="{CORE}/tree/v0.18.0/timing">test</a> compares the jumps and memory addresses of one build with six secrets. It covers <code>v4.local</code> and not <code>sign_public</code>.</li>
  <li><strong>That the definition fits the standard.</strong> The tests run all official vectors for version 4.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the library. Its <a href="{CORE}/tree/v0.18.0/paseto">page</a> has every contract and every limit.</p>""",
    ),
    dict(
        slug="check-a-passkey-login-with-proved-code",
        question="How do I check a passkey login with proved code?",
        summary="What a server has to check in a passkey login, a short function in Rattle that does it, and the steps that stay with the server.",
        answer=("Call <code>verify</code> from RattleStack Core's passkey library with the stored key, your site, the challenge that you sent and the "
                "stored count. It is proved to accept a login exactly if the signature, the challenge, the origin, the flags and the count are right "
                "by its written definition. The challenge and the lookup of the key are up to your server. It has not been audited, so "
                "do not protect real secrets with it."),
        body=f"""<h2>What has to be checked</h2>
<p>For a login, your server sends a random challenge. The browser returns an id that names the passkey, and three pieces of data: the client data, the authenticator data and a signature over both. The rules are in section 7.2 of <a href="https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion">Web Authentication Level 3</a>, a W3C Recommendation.</p>
<ol>
  <li><strong>The signature</strong>, with the public key that you stored for this passkey.</li>
  <li><strong>The client data:</strong> it is for a login, and it has your challenge and your origin.</li>
  <li><strong>The authenticator data:</strong> it is for your site, and it says that the user was there and was verified, by a PIN or a fingerprint for example.</li>
  <li><strong>The sign count:</strong> it has grown since the last login, or both counts are zero.</li>
</ol>

<h2>The function</h2>
<p>First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.16.0. This is <code>src/lib.rt</code>, for the site <code>example.org</code>. Put your own there.</p>
{code("""use stack_passkey::{Login, Policy, PublicKey, decode_cose_key, verify};

ghost { use Rattle.stack_passkey.types as passkey };
ghost { from Rattle.stack_passkey.specs.Defs use Counted, KeyRight, cose_of };

/// What the server stored for one passkey.
#[derive(Clone, Copy)]
pub struct Credential {
    pub key: PublicKey,
    pub sign_count: u32,
}

/// The record for a new passkey, from the key and the count in a registration that you have checked.
#[total]
pub fn enroll(cose_key: &[u8], sign_count: u32) -> Option<Credential>
    ensures key {
        (made : types.Credential) → result ≡ Some made
            → (cose_key.now ≡ cose_of made.key) × KeyRight made.key
    }
    ensures count { (made : types.Credential) → result ≡ Some made → made.sign_count ≡ sign_count }
{
    let Some(key) = decode_cose_key(cose_key) else { return None; };
    Some(Credential { key, sign_count })
}

/// Check one login. `challenge` is what this server sent for it and has now deleted.
#[total]
pub fn log_in(
    credential: &Credential, challenge: &[u8], authenticator_data: &[u8], client_data: &[u8], signature: &[u8],
) -> Option<Login>
    ensures challenge { (login : passkey.Login) → result ≡ Some login → 16 ≤ length challenge.now }
    ensures verified { (login : passkey.Login) → result ≡ Some login → login.user_verified ≡ true }
    ensures counted {
        (login : passkey.Login) → result ≡ Some login → Counted credential.now.sign_count login.sign_count
    }
{
    if challenge.len() < 16 {
        return None;
    }
    let policy = Policy::new(b"example.org", b"https://example.org");
    match verify(
        &credential.key, &policy, challenge, credential.sign_count, authenticator_data, client_data, signature,
    ) {
        Ok(login) => Some(login),
        Err(_) => None,
    }
}""")}
<p><code>Policy::new</code> demands that the user was verified, and refuses a login from a frame of another site. The <code>ensures</code> clauses of <code>log_in</code> say that whoever gets in was verified, with a count that the stored one allows, for a challenge of at least 16 bytes. We set <code>user_verification</code> to false to see what happens, and the prover refused the program.</p>
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "passkey_login",
    deps = ["@rattlestack_core//passkey:stack_passkey"],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}
<p>All arguments are bytes. If the browser sent base64url text, decode it first. <code>challenge</code> is the random bytes, before base64url. The client data has no limit in the library, so limit the size of a request.</p>

<h2>The key, at registration</h2>
<p>Core's <a href="{CORE}/tree/v{CORE_VERSION}/enroll">enroll</a> library checks a whole registration, by section 7.1 of the standard, and returns the key, the credential id and the sign count to store. Ask the browser for the attestation <code>none</code>, which is the default. Every other format is refused. A few authenticators attest for themselves even so, and <a href="{CORE}/tree/v{CORE_VERSION}/attest">attest</a> checks those. With <code>none</code> no signature is checked at registration, so only the first login shows that the user has the private key. The sender chooses the format, so this is true of every registration on a server that accepts <code>none</code>.</p>
<p>If you allow Ed25519, refuse a new key if <code>stack_ed25519::has_small_order</code> is true for it. For those few keys anyone can write a signature, so anyone could log in. The standard does not ask for this. <code>enroll</code> refuses such a key since Core 0.25.0, and so does <code>attest</code>. If you stored Ed25519 keys with an older version, go through them once and remove those for which it is true.</p>
<p>If you check registrations with other code, you can read the key alone:</p>
<p>A new passkey comes with its public key in a form called COSE. <code>decode_cose_key</code> reads two kinds: ES256 on P-256, which has 77 bytes, and EdDSA with Ed25519, which has 42. Every other kind, another order of the fields and extra bytes are refused. A P-256 key also has to be a point of the curve.</p>
<p>Cut the key out of the authenticator data of the registration first. By <a href="https://www.w3.org/TR/webauthn-3/#sctn-attested-credential-data">section 6.5.1</a>, bytes 53 and 54, counted from 0, are the length of the credential id, with the high byte first. The id starts at byte 55, and the key follows it. The browser's <code>getPublicKey()</code> gives another form, which is refused.</p>
<p>This step reads a key. It does not check the registration that the key came in.</p>

<h2>Which mistakes this rules out</h2>
<p>The contract says that a login is accepted exactly if a <a href="{CORE}/blob/v0.18.0/passkey/specs/Defs.antt">written definition</a>, <code>Accepted</code>, holds. The names in brackets are the lines of the definition that such a login breaks.</p>
<ul>
  <li><strong>A wrong signature</strong> (<code>signed</code>). It has to be right for your stored key and for all bytes of both pieces of data.</li>
  <li><strong>An answer to another challenge</strong> (<code>challenge</code>). It has to be the one that you pass.</li>
  <li><strong>A login made on another site</strong> (<code>origin</code>, <code>rp_id</code>). The origin is compared byte by byte, so <code>https://example.org.evil.example</code> does not pass.</li>
  <li><strong>A registration sent as a login</strong> (<code>type_right</code>). The type has to be <code>webauthn.get</code>.</li>
  <li><strong>A login in a frame of another site</strong> (<code>cross_origin</code>, <code>top_origin</code>). You can allow one such site in the policy.</li>
  <li><strong>A user who was not there or not verified</strong> (<code>present</code>, <code>verified</code>). You can turn the second check off in the policy.</li>
  <li><strong>A count that did not grow</strong> (<code>counted</code>). This can mean that the passkey was copied. An authenticator that always sends zero passes while the stored count is zero, so for it the count shows nothing.</li>
  <li><strong>Flags or a length that do not fit together</strong> (<code>backup</code>, <code>form</code>).</li>
  <li><strong>A name that occurs twice</strong> (<code>type_right</code>, <code>challenge</code>, <code>origin</code>, <code>cross_origin</code>, <code>top_origin</code>). Two programs could read different values. Other names in the client data are not checked for this.</li>
</ul>
<p>More than 1024 bytes of authenticator data or 768 of challenge are refused too (<code>fits</code>). Those limits are the library's, not the standard's.</p>

<h2>What is left to your server</h2>
<p><strong>A login is not safe without these steps.</strong> The library remembers nothing and cannot see whether you did them.</p>
<ul>
  <li><strong>A fresh challenge, used once.</strong> Make at least 16 random bytes for every login, and keep them on the server. Delete them when an answer comes, right or wrong, and let them expire. If you accept a challenge twice, an old login can be sent again. The function above checks only the length.</li>
  <li><strong>The right key.</strong> Look up the passkey by the credential id in the answer. See that it belongs to the user who logs in, and that <code>userHandle</code>, if there is one, names that user. Without a user name to start from, <code>userHandle</code> has to be there. If you sent a list of allowed passkeys, the id has to be in it.</li>
  <li><strong>Storing the count.</strong> After a login, store the new <code>sign_count</code> and <code>backed_up</code>. Two logins at the same time can both pass against the same stored count, so read and store it in one transaction.</li>
  <li><strong>Registration.</strong> Section 7.1 of the standard has its own list of checks, such as that the credential id is not taken yet. The passkey library does none of them. <a href="{CORE}/tree/v{CORE_VERSION}/enroll">enroll</a> does most, and its page lists those that stay with your server.</li>
  <li><strong>Extensions,</strong> if you use any, and a change of <code>backup_eligible</code>, which should never happen.</li>
  <li><strong>The rest of the login:</strong> TLS, the session that follows, and a limit on how often someone can try.</li>
</ul>

<h2>When a login is refused</h2>
<p><code>verify</code> returns the reason, for your own log. Tell the sender only that the login was refused. Every reason but <code>TooLong</code> and <code>Signature</code> means that the signature was right.</p>
<p><code>SignCount</code> means that all else was right and only the count was not. The standard calls that a signal, but not proof, of a copied passkey, and leaves the decision to you. The function above refuses it.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That these signatures are hard to forge, and that nobody finds two strings with the same SHA-256, are assumptions.</li>
  <li><strong>Timing.</strong> The proofs cover the output, not how long it takes.</li>
  <li><strong>Other keys.</strong> RS256, ES384, ES512 and Ed448 are not in the library, so a passkey with such a key cannot log in.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the library. Its <a href="{CORE}/tree/v0.18.0/passkey">page</a> has every rule, and each place where it is stricter than the standard.</p>""",
    ),
    dict(
        slug="check-that-an-entry-is-in-a-public-log",
        question="How do I check that an entry is in a public log?",
        summary="A command that checks an inclusion proof and a signed checkpoint, shown on a real entry of Go's checksum database.",
        answer=("With the log's public key and a proof file. RattleStack's log_check, for x86-64 Linux, exits with 0 only if the key signed the "
                "checkpoint and the proof leads from your entry to it. That is proved for the whole program. It needs no network, and it has not been audited."),
        body=f"""<h2>What a transparency log is</h2>
<p>It is a public list that is only meant to grow. Go's checksum database, <a href="https://sum.golang.org">sum.golang.org</a>, is one. It lists the hashes of each module version, so that everyone can get the same code for the same version. You do not need the whole list to check one entry. Two small things are enough.</p>
<ul>
  <li><strong>The signed checkpoint</strong> has the number of entries and one hash, the root, that stands for all of them. The log signs it, and so says which list it vouches for.</li>
  <li><strong>The inclusion proof</strong> is the number of your entry and a few more hashes. Hashed together with your entry in the right order, they have to give the root. The log below has 75 million entries, and the proof has 27 hashes.</li>
</ul>

<h2>Get the command</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/log_check-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x log_check-x86_64-linux""")}

<h2>Check a real entry</h2>
<p>Core's tests have a recorded answer of sum.golang.org for the module <code>rsc.io/quote</code> v1.5.2: the entry, its number, the hashes and the checkpoint.</p>
{code("""curl -fLO https://raw.githubusercontent.com/rattle-stack/core/v0.18.0/checkpoint/tests/vectors/gosumdb.json""")}
<p>Go's server does not hand out proof files, so these lines put the parts into <a href="https://c2sp.org/tlog-proof">the format</a> that the command reads. They need Python 3.</p>
{code(r"""python3 - <<'END'
import base64, json

found = json.load(open("gosumdb.json", "rb"))
text = f"c2sp.org/tlog-proof@v1\nindex {found['index']}\n"
for one in found["path"]:
    text += base64.b64encode(bytes.fromhex(one)).decode() + "\n"
text += "\n" + found["note"]
open("entry.tlog-proof", "wb").write(text.encode())
open("entry", "wb").write(found["record"].encode())
END
cat entry""")}
<p>The last line prints the entry. It is two lines, as in a <code>go.sum</code> file:</p>
{code("""rsc.io/quote v1.5.2 h1:w5fcysjrx7yqtD/aO+QwRjYZOKnaM9Uh2b40tElTs3Y=
rsc.io/quote v1.5.2/go.mod h1:LzX7hefJvL54yjefDEDHNONDjII0t9xZLPXsUe+TKr0=""")}
<p>Now check it. The three arguments are the log's key, the first line of its checkpoints and the text of the proof file. The key is the Ed25519 one <a href="https://github.com/golang/go/blob/master/src/cmd/go/internal/modfetch/key.go">in Go's source</a>.</p>
{code("""KEY=sum.golang.org+033de0ae+Ac4zctda0e5eza+HJyk9SxEdh+s3Ux18htTTAD8OuAn8
./log_check-x86_64-linux "$KEY" "go.sum database tree" "$(cat entry.tlog-proof)" < entry
echo $?""")}
<p>It prints only the exit code, <code>0</code>. Now change one digit of the hash in the entry:</p>
{code("""sed 's/h1:w5/h1:w6/' entry |
  ./log_check-x86_64-linux "$KEY" "go.sum database tree" "$(cat entry.tlog-proof)"
echo $?""")}
<p>It prints:</p>
{code("""The proof does not show that this entry is in the log.
1""")}
<p>Every byte of the entry counts. Without the newline at its end it is another entry, and the exit code is 1 too.</p>

<h2>Exit codes</h2>
<ul>
  <li><strong>0:</strong> the entry is in the log of the signed checkpoint, at the number in the proof file.</li>
  <li><strong>1:</strong> the checkpoint is signed, but the proof does not show that.</li>
  <li><strong>2:</strong> there are not three arguments.</li>
  <li><strong>3:</strong> the entry could not be read, or it has 2^61 - 1 bytes or more.</li>
  <li><strong>4:</strong> the first argument is not an Ed25519 key in the form that logs publish.</li>
  <li><strong>5:</strong> the third argument is not a proof file, or is longer than 131071 bytes.</li>
  <li><strong>6:</strong> the key did not sign the checkpoint, it is no checkpoint, or its first line is not your second argument.</li>
</ul>
<p>Every code but 0 comes with a message on standard error.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Exit code 0:</strong> the key signed the checkpoint, and all of the entry was read. Every list with the size and the root of that checkpoint has your entry at that number, or else there are two different strings with the same SHA-256.</li>
  <li><strong>Exit code 1:</strong> the hashes do not lead to the root. An honest proof never gets this answer.</li>
  <li><strong>The other codes</strong> each have their own promise, so a failed read is never reported as a missing entry.</li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/examples/log_check">contract is on <code>main</code></a>.</p>

<h2>What it cannot show</h2>
<ul>
  <li><strong>That everyone sees the same log.</strong> A dishonest log can sign one tree for you and another for somebody else, and both checks give 0. To notice, compare checkpoints with other people. The command checks the signature of your key and ignores all others, also those of witnesses.</li>
  <li><strong>That the entry is true,</strong> or that the module is safe. It only shows that the log has it.</li>
  <li><strong>That the checkpoint is new.</strong> The command does not look at its age.</li>
  <li><strong>Whose key it is.</strong> Get the key from a place you trust, not from beside the proof file.</li>
</ul>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That signatures are hard to forge, and that nobody finds two strings with the same SHA-256, are assumptions.</li>
  <li><strong>Timing.</strong> The proofs do not cover it.</li>
  <li><strong>The system underneath.</strong> The proof takes Rattle's description of Linux as given.</li>
  <li><strong>The Python and shell lines.</strong> They ran as printed here, and the proof does not cover them.</li>
</ul>
<p>Rattle is a research toolchain, and nobody has audited the program.</p>""",
    ),
    dict(
        slug="check-a-post-quantum-signature-with-proved-code",
        question="How do I check a post-quantum signature (ML-DSA) with proved code?",
        summary="A small Rattle program that checks ML-DSA signatures from FIPS 204, what the context string is, and what the answer false means.",
        answer=("Call <code>verify</code>, <code>verify_65</code> or <code>verify_87</code> from RattleStack Core's mldsa library, for ML-DSA-44, ML-DSA-65 "
                "or ML-DSA-87. If the answer is true, the signature is right by a definition written from FIPS 204. That is proved for every input. "
                "The library only checks signatures, and it has not been audited, so do not protect anything of value with it."),
        body=f"""<h2>Pick the function</h2>
<p>ML-DSA is the signature scheme of <a href="https://csrc.nist.gov/pubs/fips/204/final">FIPS 204</a>, a NIST standard of August 2024. The standard says that it is believed to hold even against an attacker with a large quantum computer. It has three sets of parameters, and the signer picks one. The sizes are in bytes.</p>
<ul>
  <li><strong>ML-DSA-44:</strong> <code>verify</code>, with a public key of 1312 and a signature of 2420.</li>
  <li><strong>ML-DSA-65:</strong> <code>verify_65</code>, with a public key of 1952 and a signature of 3309.</li>
  <li><strong>ML-DSA-87:</strong> <code>verify_87</code>, with a public key of 2592 and a signature of 4627.</li>
</ul>
<p>Each takes the public key, the message, the context and the signature, in this order, and returns true or false. Decide in your program which set you expect.</p>

<h2>A small program</h2>
<p>It checks an ML-DSA-65 signature of a file. First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.16.0. This is <code>src/main.rt</code>:</p>
{code("""//! mldsa_check PUBLIC_KEY SIGNATURE MESSAGE
//!
//! The three arguments are paths of files. The first two hold the raw bytes.

use stack_mldsa::verify_65;
use std::env::Args;

ghost { from Rattle.stack_mldsa.specs.Defs use ML-DSA-65 as ML_DSA_65, Verify };

/// The context that the signer used. The standard's default is the empty string.
const CONTEXT: &[u8] = b"";

/// Whether the signature is right. A key or a signature of another length is refused.
#[total]
fn signed(public_key: &[u8], message: &[u8], context: &[u8], signature: &[u8]) -> bool
    ensures yes { result ≡ true → Verify ML_DSA_65 public_key.now message.now signature.now context.now }
{
    let Some(public_key) = public_key.as_array::<1952>() else { return false; };
    let Some(signature) = signature.as_array::<3309>() else { return false; };
    verify_65(public_key, message, context, signature)
}

/// The bytes of the file that the next argument names.
#[unconfined]
fn next_file(arguments: &mut Args) -> Option<Vec<u8>> {
    let path = std::str::from_utf8(arguments.next_bytes()?).ok()?;
    std::fs::read(path).ok()
}

#[unconfined]
fn main() -> u8 {
    let mut arguments = std::env::args();
    let Some(_name) = arguments.next_bytes() else { return 2; };
    let Some(public_key) = next_file(&mut arguments) else { return 2; };
    let Some(signature) = next_file(&mut arguments) else { return 2; };
    let Some(message) = next_file(&mut arguments) else { return 2; };
    if signed(&public_key, &message, CONTEXT, &signature) {
        println!("right");
        0
    } else {
        println!("refused");
        1
    }
}""")}
<p>The <code>ensures</code> clause says that if <code>signed</code> returns true, the signature is right by the definition. It covers that function. <code>main</code> reads the files and has no contract. For another set, change the function, the two sizes, and the set that the <code>ghost</code> line and the clause name.</p>
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "mldsa_check",
    deps = [
        "@rattle//library/std",
        "@rattlestack_core//mldsa:stack_mldsa",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use with_elements

pub ruleset default_tactic = (with_elements)""")}

<h2>Try it</h2>
<p>Core's tests have published signatures. These lines take one from the <a href="https://github.com/C2SP/wycheproof">Wycheproof</a> project and write its three parts to files. They need Python 3.</p>
{code("""curl -fLO https://raw.githubusercontent.com/rattle-stack/core/v0.18.0/mldsa/tests/vectors.json""")}
{code("""python3 - <<'END'
import json

tests = json.load(open("vectors.json", "rb"))
case = next(c for c in tests["cases"] if c["name"] == "wycheproof-65-1")
open("key", "wb").write(bytes.fromhex(tests["keys"][case["key"] - 1]))
open("signature", "wb").write(bytes.fromhex(case["signature"]))
open("message", "wb").write(bytes.fromhex(case["message"]))
END""")}
<p>The message is <code>Hello world</code>, and the context is empty. Now check it, and then check another message with the same signature:</p>
{code("""./mldsa_check key signature message
echo $?
echo "Hello word" > other
./mldsa_check key signature other
echo $?""")}
<p>It prints:</p>
{code("""right
0
refused
1""")}
<p>The program exits with 0 for a right signature, 1 for a refused one, and 2 if an argument is missing or a file cannot be read. The first signature is right: Core's build evaluates the definition on it, step by step, as part of a proof.</p>

<h2>The context string</h2>
<p>A signer can add up to 255 bytes that say what the signature is for, such as the name of a protocol. They are signed with the message but are not in the signature, so you have to know them. The standard's default is the empty string.</p>
<ul>
  <li>Pass exactly the bytes that the signer used. They are part of what was signed.</li>
  <li>With more than 255 bytes the answer is false.</li>
  <li>Use a constant of your program. If the context comes along with the message, it no longer tells you what the signature was for.</li>
</ul>

<h2>What true and false mean</h2>
<p><strong>True is always the standard's answer.</strong> The contract calls this <code>sound</code>.</p>
<p><strong>False has one gap.</strong> Two steps of the standard read the output of a hash function until they have enough numbers, with no upper limit. The library stops after a fixed number of bytes and then returns false:</p>
<ul>
  <li><strong>1008 bytes</strong> for each polynomial that is made from the public key (<code>RejNTTPoly</code>).</li>
  <li><strong>272 bytes</strong> for the one that is made from the signature (<code>SampleInBall</code>).</li>
</ul>
<p>If both steps end within these limits, false is the standard's answer too. The contract calls this <code>complete</code>. If they do not, a signature that the standard accepts is refused.</p>
<p>Appendix C of the standard says that programs should not have such limits. If they do, 894 and 221 bytes are the lowest that it allows, and for those it gives a probability of about 2<sup>-256</sup> or less. That number is the standard's, and nothing here proves it. In the published tests that we use, the longest run of the first kind takes 783 bytes.</p>

<h2>What it does not do</h2>
<ul>
  <li><strong>Signing and making keys.</strong> The library only checks.</li>
  <li><strong>HashML-DSA.</strong> This variant signs a hash of the message, and the standard keeps the two apart. The library has no function for it. Hashing the message yourself does not help.</li>
  <li><strong>Key files.</strong> The functions take the raw bytes of FIPS 204. They read no PEM files and no certificates.</li>
  <li><strong>Whose key it is.</strong> Get the public key from a place you trust, not from beside the signature.</li>
</ul>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> No theorem says that these signatures are hard to forge, with or without a quantum computer.</li>
  <li><strong>That every signature made by the standard's signer is accepted.</strong> Published test signatures cover it.</li>
  <li><strong>Timing.</strong> The proofs cover the output, not how long it takes. Nothing in a check is secret.</li>
</ul>
<p>Rattle is a research toolchain. Nobody has audited the library, and there is no independent review. Its <a href="{CORE}/tree/v0.18.0/mldsa">page</a> says more about the limits, and the <a href="{CORE}/blob/v0.18.0/mldsa/specs/Defs.antt">definition</a> uses the names and algorithm numbers of the standard.</p>""",
    ),
    dict(
        slug="agree-on-a-post-quantum-secret-with-proved-code",
        question="How do I agree on a post-quantum shared secret (X-Wing, ML-KEM) with proved code?",
        summary="Three steps in Rattle that give two sides the same 32 secret bytes, the random bytes you have to bring, and what is not proved.",
        answer=("Use RattleStack Core's xwing library. One side calls <code>generate_key_pair</code>, the other calls <code>encapsulate</code>, and the first "
                "calls <code>decapsulate</code>. Each function is proved to return what a definition written from the X-Wing draft says. That both sides "
                "get the same secret is tested and not proved. You bring the random bytes. The library has not been audited, so do not "
                "protect real secrets with it."),
        body=f"""<h2>Pick the library</h2>
<p><strong>Use <a href="{CORE}/tree/v0.18.0/xwing">xwing</a> if you can choose.</strong> X-Wing runs two key agreements, X25519 and the post-quantum ML-KEM-768, and hashes both results into one secret. Its authors say that, if the hash function SHA-3 is secure, it is enough that one of the two is. Nothing here proves that.</p>
<p><strong>X-Wing is still a draft.</strong> The library follows version 11 of an <a href="https://www.ietf.org/archive/id/draft-connolly-cfrg-xwing-kem-11.txt">Internet-Draft</a>, of 23 September 2026. A later version can give other keys, ciphertexts or secrets. Both sides need the same version, so do not keep keys that have to work for years.</p>
<p><strong>Use <a href="{CORE}/tree/v0.18.0/mlkem">mlkem</a> if a protocol asks for ML-KEM-768 itself</strong>, or if it joins ML-KEM-768 with X25519 in its own way, as TLS does. ML-KEM is in <a href="https://csrc.nist.gov/pubs/fips/203/final">FIPS 203</a>, a NIST standard of August 2024. We advise against ML-KEM without a second key agreement, because then a mistake in it can give the secret away.</p>

<h2>The three steps</h2>
<ol>
  <li><strong>The receiver makes a key pair.</strong> <code>generate_key_pair</code> takes a seed and returns the public key. The seed is the secret key. Keep it, and send the public key.</li>
  <li><strong>The sender makes a secret.</strong> <code>encapsulate</code> takes the public key and random bytes. It returns the secret and writes a ciphertext. Send the ciphertext, and keep the secret.</li>
  <li><strong>The receiver finds the secret.</strong> <code>decapsulate</code> takes the seed and the ciphertext, and returns the secret.</li>
</ol>
<p>These are the sizes in bytes:</p>
<ul>
  <li><strong>xwing:</strong> a seed of 32, a public key of 1216, 64 random bytes for the sender, a ciphertext of 1120 and a secret of 32.</li>
  <li><strong>mlkem:</strong> two seeds of 32, a public key of 1184, a secret key of 2400, 32 random bytes for the sender, a ciphertext of 1088 and a secret of 32. Step 1 is called <code>keygen</code> there, and you keep the secret key that it writes.</li>
</ul>
<p>The sizes are in the types, so check the length of what arrives before you call a function.</p>

<h2>The code</h2>
<p>First <a href="../add-a-rattle-dependency/">add Core to your project</a>. The library is in Core from version 0.16.0. This is <code>src/lib.rt</code>, with the three steps and a function that makes keys from the secret:</p>
{code("""use stack_hkdf::{expand, extract};
use stack_xwing::{decapsulate, encapsulate, generate_key_pair};

ghost { from std.Option use some };
ghost { use Rattle.stack_hkdf.specs as hkdf };
ghost { use Rattle.stack_xwing.specs as xwing };

/// Step 1, on the receiving side: the public key for `seed`. The seed is the secret key.
#[total]
pub fn public_key(seed: &[u8; 32]) -> Option<[u8; 1216]>
    ensures made {
        (public : List ℕ) → result ≡ Some public
            → xwing.GenerateKeyPairDerand 1008 seed.now ≡ some (seed.now, public)
    }
{
    generate_key_pair(seed)
}

/// Step 2, on the sending side: a new secret, and the ciphertext to send.
#[total]
pub fn send(public: &[u8; 1216], random: &[u8; 64], ciphertext: &mut [u8; 1120]) -> Option<[u8; 32]>
    ensures shared {
        (secret : List ℕ) → result ≡ Some secret
            → xwing.KeyCheck public.now
                × xwing.EncapsulateDerand 1008 public.now random.now ≡ some (secret, ciphertext.new)
    }
    ensures kept { result ≡ None → ciphertext.new ≡ ciphertext.old }
{
    encapsulate(public, random, ciphertext)
}

/// Step 3, on the receiving side: the secret for a ciphertext. A changed ciphertext gives another secret.
#[total]
pub fn receive(seed: &[u8; 32], ciphertext: &[u8; 1120]) -> Option<[u8; 32]>
    ensures shared {
        (secret : List ℕ) → result ≡ Some secret → xwing.Decapsulate 1008 ciphertext.now seed.now ≡ some secret
    }
{
    decapsulate(seed, ciphertext)
}

/// A key for one purpose, which `info` names. Both sides call it with the same `info`.
#[total]
pub fn key_for(secret: &[u8; 32], info: &[u8]) -> [u8; 32]
    ensures key { result ≡ hkdf.expand (hkdf.extract [] secret.now) info.now 32 }
{
    let mut key = [0u8; 32];
    expand(&extract(&[], secret), info, &mut key);
    key
}""")}
<p>The <code>ensures</code> clauses say that each answer is the one of the written definition. The number 1008 is a limit that the part about <code>None</code> explains.</p>
<p>This is <code>BUILD.bazel</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(
    name = "agree",
    visibility = ["//visibility:public"],
    deps = [
        "@rattlestack_core//hkdf:stack_hkdf",
        "@rattlestack_core//xwing:stack_xwing",
    ],
)""")}
<p>And this is <code>proofs/Lib.antt</code>. It names the tactic that finds the proof:</p>
{code("""from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic""")}

<h2>Try it</h2>
<p>This program plays both sides. It is <code>example/src/main.rt</code>:</p>
{code("""//! Both sides in one program. It exits with 0 if they agree, and a changed ciphertext gives another secret.
#![total]

use agree::{public_key, receive, send};

fn main() -> u8 {
    // Fixed bytes, only for this example. A real program must bring fresh random bytes.
    let seed = [4u8; 32];
    let public = match public_key(&seed) {
        Some(public) => public,
        None => [0u8; 1216],
    };
    let mut ciphertext = [0u8; 1120];
    let sent = send(&public, &[5u8; 64], &mut ciphertext);
    let received = receive(&seed, &ciphertext);
    let agreed = match (sent, received) {
        (Some(one), Some(other)) => one == other && one[0] == 0x76 && one[31] == 0x0a,
        _ => false,
    };
    // A changed ciphertext gives another secret, and no error.
    ciphertext[0] ^= 1;
    let differs = match (sent, receive(&seed, &ciphertext)) {
        (Some(one), Some(other)) => one != other,
        _ => false,
    };
    if !agreed || !differs { return 1; }
    0
}""")}
<p>It needs its own <code>example/BUILD.bazel</code>, and a copy of the proof file above as <code>example/proofs/Lib.antt</code>:</p>
{code("""load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "run_example",
    deps = ["//:agree"],
)""")}
<p>The program prints nothing. It exits with 0 if both sides have the same secret and the changed ciphertext gave another one, and with 1 if not. For these fixed bytes the secret starts with the byte 0x76 and ends with 0x0a.</p>

<h2>Bring fresh random bytes</h2>
<p><strong>The library makes no random bytes, and it cannot see whether yours are good.</strong> Whoever knows the seed can open every ciphertext for that key. Whoever knows the sender's 64 bytes knows that secret.</p>
<ul>
  <li>Take them from the random generator of your operating system. Never use fixed bytes, a clock or a password.</li>
  <li>Take 64 new bytes for every call of <code>encapsulate</code>, and a new seed for every key pair.</li>
  <li>Keep them secret, and never log them. The library does not wipe its copies from memory.</li>
</ul>
<p>On Linux, the system call <a href="https://man7.org/linux/man-pages/man2/getrandom.2.html">getrandom</a> gives such bytes. This function needs <code>@rattle//library/std</code> in <code>deps</code>:</p>
{code("""use std::os::linux;

/// 32 fresh random bytes from the Linux kernel. None if it does not give all of them.
#[unconfined]
fn fresh_seed() -> Option<[u8; 32]> {
    let mut seed = [0u8; 32];
    if linux::getrandom(&mut seed, 0) == 32 { Some(seed) } else { None }
}""")}
<p>For the sender, write 64 in place of 32. If the answer is <code>None</code>, stop. Do not go on with the zeros. FIPS 203 asks for an approved generator with a strength of at least 192 bits for ML-KEM-768. If you have to follow that standard, check that your system's generator is one.</p>

<h2>What None means</h2>
<p>ML-KEM makes a public matrix from the output of a hash function, which it reads until it has enough numbers. The library stops after 1008 bytes for each entry of the matrix. FIPS 203 says that programs should not have such a limit if they can avoid it. If they do, 840 bytes is the lowest that it allows, and for that it gives a probability of 2<sup>-261</sup> that they are not enough. Nothing here proves that number. In xwing, this is what <code>None</code> means:</p>
<ul>
  <li><strong>From <code>generate_key_pair</code>:</strong> the limit was reached. Try again with a new seed.</li>
  <li><strong>From <code>encapsulate</code>:</strong> the ML-KEM part of the public key is not valid, or the limit was reached. Other random bytes do not help. The receiver has to send another key.</li>
  <li><strong>From <code>decapsulate</code>:</strong> the limit was reached for this seed. A seed that gave a public key gives a secret for every ciphertext. That is proved.</li>
</ul>

<h2>A changed ciphertext gives no error</h2>
<p><strong><code>decapsulate</code> never says that a ciphertext was wrong.</strong> If a byte was changed on the way, the receiver gets another secret, and the answer is <code>Some</code> as always. FIPS 203 demands this of ML-KEM: a program must not tell that the check inside failed.</p>
<p>So the two sides notice only later, when the first message under the secret does not open. Encrypt that message with a cipher that refuses a wrong key, such as <a href="{CORE}/tree/v0.18.0/aead">aead</a>, and treat a refusal as a failed agreement.</p>

<h2>Make keys from the secret</h2>
<p>Put the secret through <a href="{CORE}/tree/v0.18.0/hkdf">hkdf</a>, and take one key for each purpose. The function <code>key_for</code> above does that. Give each key its own <code>info</code>, such as <code>b"my protocol v1, sender to receiver"</code> and <code>b"my protocol v1, receiver to sender"</code>. The same <code>info</code> gives the same key again. Both sides have to use the same bytes.</p>

<h2>What it does not do</h2>
<ul>
  <li><strong>It does not say who is on the other side.</strong> Anyone can make a secret for a public key. Someone in the middle can put their own public key in place of the right one. Sign the public key, or get it in a way that you trust. The receiver learns nothing about who sent the ciphertext.</li>
  <li><strong>It encrypts nothing.</strong> You get 32 bytes, and the cipher is up to you.</li>
  <li><strong>It reads no key files.</strong> The functions take raw bytes, and no certificates.</li>
</ul>

<h2>What is proved</h2>
<p>Each of the three functions returns exactly what the <a href="{CORE}/blob/v0.18.0/xwing/specs/Defs.antt">definition</a> says, for every input, and none of them can panic. The definition uses the names and section numbers of the draft. It builds on those of <a href="{CORE}/blob/v0.18.0/mlkem/specs/Defs.antt">mlkem</a>, x25519 and sha3.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>That both sides get the same secret.</strong> Test vectors cover it, among them the three of the draft. It is no theorem. ML-KEM itself can fail here: FIPS 203 gives a rate of 2<sup>-164.8</sup> for ML-KEM-768. Nothing is proved about the curve of X25519 either.</li>
  <li><strong>Security.</strong> No theorem says that the secret is hard to find, with or without a quantum computer, or that it stays safe if one of the two parts is broken.</li>
  <li><strong>Timing.</strong> The proofs cover the output, not how long it takes. A <a href="{CORE}/tree/v0.18.0/timing">test</a> runs one compiled build with six values of the sender's random bytes, and compares every jump and every memory address. It does not vary the seed, because the public matrix is made from it, and the time to read the matrix depends on it.</li>
</ul>
<p>Rattle is a research toolchain. Nobody has audited the library, and there is no independent review. Its <a href="{CORE}/tree/v0.18.0/xwing">page</a> has every contract and says more about the limits.</p>""",
    ),
    dict(
        slug="check-a-signed-download-with-proved-code",
        question="Can I check a signed download with proved code?",
        summary="A command that checks minisign signatures, such as those on Zig releases, with a proof about the whole program.",
        answer=("Yes, on x86-64 Linux. RattleStack's minisign_verify exits with 0 only if the signature is right for the bytes that it "
                "read. That is proved for the whole program, from its arguments to its exit code. It has not been audited."),
        body=f"""<h2>Get it</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/minisign_verify-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x minisign_verify-x86_64-linux""")}
<p>You can also <a href="{CORE}/tree/v{CORE_VERSION}/examples/minisign#build">build it from source</a>, which checks the proof on your own machine.</p>

<h2>Check a Zig release</h2>
{code("""curl -O https://ziglang.org/download/0.17.1/zig-0.17.1.tar.xz
curl -O https://ziglang.org/download/0.17.1/zig-0.17.1.tar.xz.minisig
./minisign_verify-x86_64-linux \\
  RWSGOq2NVecA2UPNdBUZykf1CCb147pkmdtYxgb3Ti+JO/wCYvhbAb/U \\
  "$(cat zig-0.17.1.tar.xz.minisig)" < zig-0.17.1.tar.xz""")}
<p>It prints the comment that Zig signed and exits with 0. Change one byte of the file and it prints nothing and exits with 1. The key is the one on <a href="https://ziglang.org/download/">Zig's download page</a>.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Exit code 0:</strong> all of the input was read without an error, the key ids match, and both signatures are right: the one for the file's hash and the one for the trusted comment.</li>
  <li><strong>No early output:</strong> nothing is printed before everything has passed.</li>
  <li><strong>Exit codes 1 and 2:</strong> each has its own promise, so a failed read is never reported as a bad signature.</li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/examples/minisign">contract is on <code>main</code></a>. Core's public checks also run the command on that Zig release and compare its answers with the <code>minisign</code> program.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That signatures are hard to forge is an assumption.</li>
  <li><strong>Whose key it is.</strong> Get the key from a place you trust.</li>
  <li><strong>The system underneath.</strong> The proof takes Rattle's description of Linux as given.</li>
</ul>""",
    ),
    dict(
        slug="sign-a-file-with-proved-code",
        question="Can I sign a file with proved code?",
        summary="A command that signs files for minisign, and is proved to write only a signature that verifies.",
        answer=("Yes, on x86-64 Linux, with a minisign Ed25519 key, with or without a password. RattleStack's minisign_sign checks its own "
                "signature before it writes it, and that is proved for the whole program. It has not been audited, so do not "
                "sign releases that people rely on with it."),
        body=f"""<h2>Get it</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/minisign_sign-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x minisign_sign-x86_64-linux""")}
<p>You can also <a href="{CORE}/tree/v{CORE_VERSION}/examples/minisign_sign#build-and-test">build it from source</a>, which checks the proof on your own machine.</p>

<h2>Try it</h2>
<p>This makes a key with <a href="https://jedisct1.github.io/minisign/">minisign</a> 0.11, signs a file with the proved program, and checks it with minisign.</p>
{code("""minisign -G -W -p minisign.pub -s minisign.key
echo hello > hello.txt
./minisign_sign-x86_64-linux "version 1" 3< minisign.key < hello.txt > hello.txt.minisig
minisign -V -p minisign.pub -m hello.txt""")}
<p>The newest minisign makes another type of key unless you add <code>-E</code>. The program reads only the Ed25519 type. <a href="../check-a-signed-download-with-proved-code/">minisign_verify</a> accepts the signature too.</p>

<h2>Use a key with a password</h2>
<p>Without <code>-W</code>, minisign protects the key with a password. Give that password on descriptor 4, on one line. In bash, these lines ask for it, so it is in no file and no argument:</p>
{code("""read -rsp 'Password: ' p; echo >&2
./minisign_sign-x86_64-linux "version 1" 3< minisign.key 4< <(printf %s "$p") < hello.txt > hello.txt.minisig
unset p""")}
<p><strong>This needs about 1 GiB of memory,</strong> because minisign makes each guess of a password that expensive. With a wrong password, the program writes no signature, says so on standard error and exits with 4. This works from Core 0.17.0 on.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Exit code 0:</strong> the key and the whole file were read, and one signature file was written: the one that the format gives for that key, that file and that comment.</li>
  <li><strong>The signature verifies</strong> with the public key that belongs to the secret key, by the same definition that minisign_verify is proved against. This assumes nothing about the curve, because the program checks before it writes.</li>
  <li><strong>At every moment,</strong> also if the program is stopped halfway: it has only read, or it is writing that file, or a message on standard error.</li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/examples/minisign_sign">contract is on <code>main</code></a>. Core's public checks also compare its files with the ones that minisign makes for the same keys. They are the same, byte for byte.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That signatures are hard to forge is an assumption.</li>
  <li><strong>Timing and memory.</strong> The program does not erase the key or the password from memory. Which memory it reads while it checks a password depends on the password, by design.</li>
  <li><strong>Your key file.</strong> Without a password, anyone who can read it can sign as you.</li>
</ul>""",
    ),
    dict(
        slug="decrypt-an-age-file-with-proved-code",
        question="Can I decrypt an age file with proved code?",
        summary="A command that decrypts age files, and is proved to write nothing until the whole file has passed.",
        answer=("Yes, on x86-64 Linux, for files encrypted to an age1... recipient. RattleStack's age_decrypt writes nothing until "
                "every byte of the file has passed. That is proved for the whole program. It has not been audited, so do not "
                "protect real secrets with it."),
        body=f"""<h2>Get it</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/age_decrypt-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x age_decrypt-x86_64-linux""")}
<p>You can also <a href="{CORE}/tree/v{CORE_VERSION}/examples/age#build-and-test">build it from source</a>, which checks the proof on your own machine.</p>

<h2>Try it</h2>
<p>This makes a key and an encrypted file with <a href="https://age-encryption.org">age</a>, then decrypts it.</p>
{code("""age-keygen -o key.txt
echo hello | age -r "$(age-keygen -y key.txt)" > hello.age
./age_decrypt-x86_64-linux 3< key.txt < hello.age""")}
<p>The key file comes in on descriptor 3. It is not an argument, since other users of a machine can often see those.</p>

<h2>What happens to a damaged file</h2>
<p>We encrypted 300,000 bytes and removed the last byte of the result. Both programs exit with 1. By then age 1.1.1 had written 262,144 bytes of the text, and age_decrypt none. The age program writes each piece once that piece is right. This one waits for the end.</p>
<p>The price is memory: 506 MB for a file of 100 MB.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Exit code 0:</strong> the key file and the whole encrypted file were read, every check passed, and all of the text was written.</li>
  <li><strong>At every moment,</strong> also if the program is stopped halfway: nothing has been written, or the whole file has passed.</li>
  <li><strong>No panics.</strong></li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/examples/age">contract is on <code>main</code></a>. Core's public checks also run the command on 66 files of the age test suite and compare its answers with the <code>age</code> program.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That the encryption is hard to break is an assumption.</li>
  <li><strong>Who made the file.</strong> Anyone with your public recipient can encrypt to it.</li>
  <li><strong>Timing and memory.</strong> The program does not erase the key or the text from memory.</li>
  <li><strong>That every right file is accepted.</strong> That is tested. Passphrases and armored files are refused.</li>
</ul>""",
    ),
    dict(
        slug="encrypt-a-file-with-proved-code",
        question="Can I encrypt a file with proved code?",
        summary="A command that encrypts files the age program can open, with a proof of exactly which file it writes.",
        answer=("Yes, on x86-64 Linux. RattleStack's age_encrypt writes an age file for an age1... recipient, and the proof "
                "says exactly which file, given the random bytes that it got. It has not been audited, so do not "
                "protect real secrets with it."),
        body=f"""<h2>Get it</h2>
<p>The program is one file for x86-64 Linux on a processor with AVX2. Core's public checks built it, proved it and tested it.</p>
{code("""curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/age_encrypt-x86_64-linux
curl -fLO https://github.com/rattle-stack/core/releases/download/v0.18.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x age_encrypt-x86_64-linux""")}
<p>You can also <a href="{CORE}/tree/v{CORE_VERSION}/examples/age_encrypt#build-and-test">build it from source</a>, which checks the proof on your own machine.</p>

<h2>Try it</h2>
<p>This makes a key with <a href="https://age-encryption.org">age</a>, encrypts a file with the proved program, and opens it with age.</p>
{code("""age-keygen -o key.txt
age-keygen -y key.txt > recipient.txt
echo hello | ./age_encrypt-x86_64-linux 3< recipient.txt > hello.age
age -d -i key.txt hello.age""")}
<p><a href="../decrypt-an-age-file-with-proved-code/">age_decrypt</a> opens it too.</p>

<h2>What is proved</h2>
<ul>
  <li><strong>Which file it writes.</strong> The program asks the kernel once for 64 random bytes: 32 for the ephemeral secret, 16 for the file key and 16 for the nonce. With exit code 0 it has written the age file for that recipient, that text and those bytes, and nothing else.</li>
  <li><strong>The recipient can open it,</strong> by the same definition that age_decrypt is proved against. This has one condition, which the contract names: that X25519 gives both sides the same secret. That is a fact about the curve, and it is not proved here.</li>
  <li><strong>No panics.</strong></li>
</ul>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/examples/age_encrypt">contract is on <code>main</code></a>. A program that used some of the random bytes twice would still pass a test that encrypts and decrypts. It does not meet this contract.</p>

<h2>What is not proved</h2>
<ul>
  <li><strong>Security.</strong> That the encryption is hard to break is an assumption.</li>
  <li><strong>That the random bytes are random.</strong> The proof says only that they came from the kernel's <code>getrandom</code>.</li>
  <li><strong>Timing and memory.</strong> The program does not erase the keys or the text from memory.</li>
  <li><strong>Who made the file.</strong> An age file does not say. Sign it if that matters.</li>
</ul>""",
    ),
    dict(
        slug="can-a-proved-program-still-be-wrong",
        question="Can a proved program still be wrong?",
        summary="Yes, if its contract says too little. We tried 1,918 wrong programs on our own contracts, and 296 were accepted.",
        answer=("Yes. A proof shows that code meets its contract, not that the contract says enough. We tried 1,918 wrong programs "
                "on the contracts of our own libraries, in eighteen rounds. The prover refused 1,621 and accepted 296, and one we did not finish. None of the 296 was a bug in our libraries."),
        body=f"""<h2>An example</h2>
<p>A function that reads messages from a stream returns a status, and callers compare it with public constants such as <code>NEED_MORE</code> and <code>TRUNCATED</code>. The contract said what the numbers 0 to 5 mean. It did not say which constant has which number. With those two constants swapped, every proof still passed, and a caller would wait forever on a stream that was cut off.</p>
<p>One more clause fixed it. The swapped version is refused now.</p>

<h2>What the 296 were</h2>
<p>The first round had 171 programs, and 13 were accepted:</p>
<ul>
  <li><strong>Constants without a value in the contract:</strong> 3, all fixed.</li>
  <li><strong>No promise for inputs of 2^61 bytes or more:</strong> 4, all fixed. The contracts now cover every input.</li>
  <li><strong>Things a contract about results cannot see:</strong> 6, such as how long a comparison takes. These stay open, and the documentation says so.</li>
</ul>
<p>The second round was on six newer libraries, for tokens, webhooks, passkeys and minisign keys. It had 50 programs, and 14 were accepted:</p>
<ul>
  <li><strong>Secrets left in a buffer that the caller lends:</strong> 3, all fixed.</li>
  <li><strong>An answer for something that is no token, or a wrong reason for a refusal:</strong> 5, all fixed.</li>
  <li><strong>Constants without a value in the contract:</strong> 4, all fixed. We had made the same mistake before.</li>
  <li><strong>Bytes changed after the result:</strong> 1, fixed.</li>
  <li><strong>Expensive work that starts before a limit is checked:</strong> 1. A contract about results cannot see it.</li>
</ul>
<p>The third and fourth rounds were on four libraries that were not released yet, for CBOR, HMAC, key derivation and HTTP message signatures. They had 139 programs, and 23 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 13, all fixed. We changed both together, and the proof passed, because it only compares the two. Lemmas about single border cases refuse those 13 now. They do not show that a definition has no other mistake.</li>
  <li><strong>Things a contract about results cannot see, or that do no harm:</strong> 10. These stay open.</li>
</ul>
<p>The fifth and sixth rounds were on three more libraries before their release, for signed COSE messages, body digests and the check for bots, and on an example. They had 217 programs, and 53 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 37. New lemmas refuse all of them now.</li>
  <li><strong>An example whose contract said too little:</strong> 2, both fixed.</li>
  <li><strong>Things that do no harm to the result:</strong> 14. These stay open.</li>
</ul>
<p>The seventh to ninth rounds were on signing and key agreement with P-256 and on Web Push, before their release. They had 190 programs, and 42 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 24. New lemmas refuse all of them now.</li>
  <li><strong>A contract that said too little:</strong> 2, both fixed.</li>
  <li><strong>Things a contract about results cannot see, or that do no harm:</strong> 16. Nine of them show something about a secret in their running time. We use them to test our timing test, and it got better by that.</li>
</ul>
<p>The tenth round was on HPKE with P-256 and on ES256 signing for tokens and COSE messages, before their release. It had 102 programs, and 17 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 11. One never counted its messages, so each of them got the same key and nonce. New lemmas refuse all of them now.</li>
  <li><strong>Things that do no harm to the result:</strong> 6. These stay open.</li>
</ul>
<p>The eleventh and twelfth rounds were on CBOR Web Tokens and on passkeys that sign their own registration, before their release. They had 296 programs, and 41 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 33. One checked every token with a key that was built in. In another, two dates changed places, and the example in the standard has the same date for both. New lemmas refuse all of them now.</li>
  <li><strong>Things that do no harm to the result:</strong> 8. These stay open.</li>
</ul>
<p>The thirteenth and fourteenth rounds were on IP addresses and web addresses, before their release. They had 289 programs, and 35 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 22. In one, the metadata address of the clouds, 169.254.169.254, counted as reachable from everywhere. New lemmas refuse all of them now.</li>
  <li><strong>Things that do no harm to the result:</strong> 13. These stay open.</li>
</ul>
<p>The fifteenth and sixteenth rounds were on <a href="../check-oauth-redirect-uris-and-pkce/">the checks of a login server</a> and on a gate for servers on your own computer, before their release. They had 237 programs, and 30 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 15. In one, the address 0.0.0.0 counted as a name of the local server. New lemmas refuse all of them now.</li>
  <li><strong>An example whose contract said too little:</strong> 6, all fixed. One took a weak way to prove a login for the strong one.</li>
  <li><strong>Things that do no harm to the result:</strong> 9. These stay open.</li>
</ul>
<p>The seventeenth and eighteenth rounds were on <a href="../find-the-authorization-server-of-an-mcp-server/">the way of a client to its login server</a> and on DPoP proofs, which tie a token to a key, before their release. They had 227 programs, and 28 were accepted:</p>
<ul>
  <li><strong>A wrong definition, with code that makes the same mistake:</strong> 23. In one, a proof for the target <code>*</code> was good for every path. New lemmas refuse all of them now.</li>
  <li><strong>A contract that said too little:</strong> 4, all fixed. The address of a server that was refused could stay in the output.</li>
  <li><strong>Things that do no harm to the result:</strong> 1. It stays open.</li>
</ul>

<h2>When the contract is right and the standard is not enough</h2>
<p>The finding that mattered most was not in any contract. Eight public keys of Ed25519 are so weak that anyone can write a signature for them. RFC 8032 does not refuse them, so our definition did not either, and the code was proved to do exactly that. The minisign program does refuse them. Since Core 0.18.0, so do our libraries for minisign and PASETO.</p>
<p>Later we found a mistake in an example of ours. It checked the signature of a web request, and did not ask that the signature covers the path. So a signature for one page was good for another. The library did exactly what its contract says. The example asked it for too little. We corrected it before the release.</p>
<p>In the sixth round we found a mistake in our advice. The README of our library for HTTP signatures took the host name from the request. With that, a site that a bot visits can send the bot's signed headers on to you and pass as the bot. Use the name of your own server. No proof could find this, because the library cannot know where a value comes from.</p>
<p>In the eighth round we gave our Web Push library the time in milliseconds, as many languages count it. It made a token that every push service refuses, and the proof was right about it. The library refuses such times now.</p>
<p>In the tenth round we found a warning that was false. Our library for HPKE wants fresh random bytes for each message, and its README said that with AES-GCM others can make messages if you use the same bytes twice. With ChaCha20-Poly1305 they can too. We made 200 such messages, and the library opened all of them. A reader could have taken the wrong one of the two for safe. We corrected it before the release.</p>
<p>In the twelfth round it was our advice again. A passkey can sign its own registration, which shows that the sender has the private key. Our draft told servers to accept registrations without such a signature too. But the sender chooses which kind to send, so somebody without the key just leaves the signature out. We tried it, and it worked. The README now says that a server which accepts both has only the protection of the weaker one. The same round registered one of those eight weak keys and then logged in 200 times with one signature. The new library refuses them.</p>
<p>In the fourteenth round it was a promise. The README of our library for web addresses said that the host that you check is the host that another program connects to. We gave the addresses that it accepts to 34 readers in nine languages. None found another host that exists, but three lost or spoiled some of the names. The README now says to hand on the address that you checked, and not the text. <a href="../fetch-a-user-url-without-ssrf/">A guide</a> shows how.</p>
<p>In the sixteenth round it was something that we had not said. Our library for local servers looks at the <code>Host</code> header, and nginx replaces that header unless you tell it not to. Behind such a proxy the proof still holds, and the check finds nothing. <a href="../protect-a-localhost-mcp-server/">A guide</a> has this and the other mistakes.</p>
<p>In the seventeenth round our advice could give a token away. We told clients to store tokens by the login server that made them. But every MCP server can name an honest login server, and then it gets the token that is meant for another one. Access tokens have to be stored by login server and resource together. <a href="../find-the-authorization-server-of-an-mcp-server/">A guide</a> shows the case.</p>
<p>In the eighteenth round it was one second. A server has to remember each DPoP proof until it is too old, and our text could be read so that it forgets the proof one second too early. In that second, a copied proof works again. <a href="../check-a-dpop-proof-on-your-server/">A guide</a> shows how long to keep it.</p>
<p>So compare your definition with what the programs that people use really refuse, and not only with the standard.</p>

<h2>Try it on your own code</h2>
<ol>
  <li>Read the contract without looking at the code.</li>
  <li>Think of a wrong program that would still satisfy it. Empty input, failure cases and the values of constants are good places to start.</li>
  <li>Put that program under the same contract and run the prover.</li>
  <li>If it passes, add a clause. Then check that the wrong program is refused and the real one still passes.</li>
</ol>
<p>The <a href="{CORE}/tree/v{CORE_VERSION}/docs/contract-attacks">full record</a> has every attempt, and the wrong programs of all eighteen rounds. The idea comes from <a href="https://github.com/anthropics/rattle/issues/1695">omnet-systems</a>, who found 22 gaps in their own library.</p>""",
    ),
]


def home() -> str:
    cards = "".join(
        f'<li><a class="card" href="./guides/{g["slug"]}/"><strong>{escape(g["question"])}</strong>'
        f'<span>{escape(g["summary"])}</span></a></li>' for g in GUIDES)
    body = f"""    <div class="hero">
      <div class="wrap">
        <p class="kicker">Libraries and tools for Rattle</p>
        <h1>Use a proved library before you write your own.</h1>
        <p class="answer">RattleStack is a package directory and a small command-line tool for <a href="https://github.com/anthropics/rattle">Rattle</a>, Anthropic's verified Rust-like language. Find a library, pin its exact release, and see what an upgrade changes in its contracts.</p>
        <div class="actions">
          <a class="button" href="{REGISTRY}">Browse packages</a>
          <a class="button plain" href="./guides/">Read the guides</a>
        </div>
      </div>
    </div>
    <div class="home">
      <div class="wrap">
        <h2>Try it in a minute</h2>
        <p>Python 3.11 or newer. No compiler is installed and no package code runs.</p>
        {code(f'''{INSTALL}
rattle-stack search packet
rattle-stack new packets --with core-binary@{STARTER_CORE}''')}
        <h2>Guides</h2>
        <ul class="cards">{cards}</ul>
        <h2>Projects</h2>
        <ul class="cards">
          <li><a class="card" href="{REGISTRY}"><strong>Package directory</strong><span>Every listing with its author, exact version, release checksum and what was checked.</span></a></li>
          <li><a class="card" href="{CORE}"><strong>Core libraries</strong><span>Libraries for bytes, frames, text, encodings, checksums, cryptography, number theory and dates, built with their proofs on every change.</span></a></li>
          <li><a class="card" href="{TOOLS}"><strong>Tools</strong><span>The command-line client, an MCP server, a Claude Code plugin and a VS Code extension.</span></a></li>
          <li><a class="card" href="https://github.com/rattle-stack/rattlebench"><strong>RattleBench</strong><span>Tasks for measuring how well coding agents write, repair and review Rattle.</span></a></li>
        </ul>
      </div>
    </div>"""
    return page("", "RattleStack · Libraries and tools for Rattle",
                "Find Rattle libraries with contracts and proofs, pin an exact release and see what an upgrade changes.", body, "home")


def guides_index() -> str:
    cards = "".join(
        f'<li><a class="card" href="./{g["slug"]}/"><strong>{escape(g["question"])}</strong>'
        f'<span>{escape(g["summary"])}</span></a></li>' for g in GUIDES)
    body = f"""    <div class="hero">
      <div class="wrap">
        <p class="kicker">Guides</p>
        <h1>Short answers for working in Rattle</h1>
        <p class="answer">Each page answers one question with commands you can copy and says what the result does and does not show.</p>
      </div>
    </div>
    <div class="home"><div class="wrap"><ul class="cards">{cards}</ul></div></div>"""
    return page("guides/", "Rattle guides · RattleStack",
                "Short answers for adding dependencies, parsing packets, checking proofs and working with coding agents in Rattle.",
                body, "guides")


def llms() -> str:
    lines = [
        "# RattleStack", "",
        "> Libraries and tools for Rattle, the verified Rust-like language from Anthropic. A package directory, a "
        "command-line client that pins exact releases, an MCP server and short guides. RattleStack is a community "
        "project independent of Anthropic.", "",
        "Before writing a byte reader, parser or numeric helper in Rattle by hand, check the package directory for a "
        "library that already has contracts and proofs.", "",
        "## Package directory", "",
        f"- [Every package on one page]({REGISTRY}llms.txt): name, version, author and summary",
        f"- [Every package with install and usage text]({REGISTRY}llms-full.txt)",
        f"- [Machine-readable index]({REGISTRY}index.json)", "",
        "## Guides", "",
    ]
    lines += [f"- [{g['question']}]({BASE}guides/{g['slug']}/): {g['summary']}" for g in GUIDES]
    lines += ["", "## Source", "",
              f"- [Tools]({TOOLS}): command-line client, MCP server, Claude Code plugin, VS Code extension",
              f"- [Core]({CORE}): eighty-one libraries built with their proofs",
              "- [Registry](https://github.com/rattle-stack/registry): the directory's reviewed metadata",
              "- [RattleBench](https://github.com/rattle-stack/rattlebench): tasks for coding agents", ""]
    return "\n".join(lines)


def outputs() -> dict[str, str]:
    files = {"index.html": home(), "guides/index.html": guides_index()}
    for item in GUIDES:
        path, html = guide(**item)
        files[path + "index.html"] = html
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for name in files:
        ET.SubElement(ET.SubElement(urlset, "url"), "loc").text = BASE + name.removesuffix("index.html")
    files["sitemap.xml"] = ET.tostring(urlset, encoding="unicode", xml_declaration=True) + "\n"
    files["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\nSitemap: {REGISTRY}sitemap.xml\n"
    files["llms.txt"] = llms()
    files["404.html"] = page("404.html", "Page not found · RattleStack", "This page does not exist.", f"""    <div class="hero"><div class="wrap">
      <h1>That page is not here.</h1>
      <p class="answer">Try the <a href="{BASE}">home page</a>, the <a href="{REGISTRY}">package directory</a> or the <a href="{BASE}guides/">guides</a>.</p>
    </div></div>""").replace('href="./', f'href="{BASE}').replace('src="./', f'src="{BASE}')
    files["styles.css"] = (ROOT / "src/styles.css").read_text(encoding="utf-8")
    files[INDEXNOW_KEY + ".txt"] = INDEXNOW_KEY + "\n"
    files[".nojekyll"] = ""
    return files


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the committed pages and write nothing")
    args = parser.parse_args(argv)
    stale = []
    for name, text in outputs().items():
        target = ROOT / name
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                stale.append(name)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    if stale:
        print("Out of date: " + ", ".join(stale) + ". Run python3 build.py.", file=sys.stderr)
        return 1
    print(f"{len(outputs())} files " + ("match" if args.check else "written"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
