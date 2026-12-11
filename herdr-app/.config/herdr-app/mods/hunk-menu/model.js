export const REVIEWS = [
  {id: "main", label: "Against local main", detail: "This worktree compared with your local main branch"},
  {id: "unstaged", label: "Unstaged changes", detail: "Tracked files compared with the staging area"},
  {id: "staged", label: "Staged changes", detail: "Changes prepared for the next commit"},
  {id: "uncommitted", label: "All uncommitted changes", detail: "Staged, unstaged, and untracked files"},
  {id: "origin", label: "Against origin/main", detail: "This worktree compared with the last fetched main"},
  {id: "latest", label: "Latest commit", detail: "Changes introduced by HEAD"},
];

const PATH = 'export PATH="$HOME/.local/share/mise/shims:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH";';

export async function reviewTab(exec, space, id) {
  const review = REVIEWS.find(row => row.id === id);
  if (!review) throw new Error("Unknown review option");
  if (!space?.folder) throw new Error("This space has no project folder");
  const options = {cwd: space.folder, on: space.machine, timeout: 15000};
  const repo = await exec("git", ["rev-parse", "--show-toplevel"], options);
  if (repo.code !== 0) throw new Error("This space is not inside a Git worktree");
  const installed = await exec("bash", ["-lc", `${PATH} command -v hunk`], options);
  if (installed.code !== 0) throw new Error(`hunk is not installed on ${space.machine || "this computer"}`);

  let args;
  if (id === "main" || id === "origin") {
    const ref = id === "main" ? "refs/heads/main" : "refs/remotes/origin/main";
    const result = await exec("git", ["rev-parse", "--verify", `${ref}^{commit}`], options);
    if (result.code !== 0) throw new Error(`${id === "main" ? "Local main" : "origin/main"} does not exist in this repository`);
    const sha = result.stdout.trim();
    if (!/^[a-f0-9]{40,64}$/.test(sha)) throw new Error("Git returned an invalid comparison commit");
    args = ["diff", sha];
  } else if (id === "staged") args = ["diff", "--staged"];
  else if (id === "uncommitted") args = ["diff", "HEAD"];
  else if (id === "latest") args = ["show", "HEAD"];

  // Git's explicit index comparison guarantees that unstaged excludes staged changes.
  const argv = id === "unstaged"
    ? ["bash", "-lc", `${PATH} set -o pipefail; git --no-pager diff --no-ext-diff --no-color | hunk patch -`]
    : ["bash", "-lc", `${PATH} exec hunk "$@"`, "herdr-hunk", ...args];
  return {space: space.id, folder: space.folder, name: `Hunk · ${review.label}`, argv};
}
