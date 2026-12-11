// Herdr machine names are labels; target is the SSH destination (and config alias).
export function zedTarget(space, machines = [], localHome = "") {
  if (!space) throw new Error("Select a space first");
  const folder = space.folder || "~";
  if (/[\x00-\x1f\x7f]/.test(folder)) throw new Error("Invalid project folder");
  if (!space.machine) {
    if (folder === "~") return localHome;
    if (folder.startsWith("~/")) return localHome + folder.slice(1);
    if (!folder.startsWith("/")) throw new Error("Expected an absolute project folder");
    return folder;
  }
  const machine = machines.find(m => m.name === space.machine);
  if (!machine?.target || /[\s/?#]/.test(machine.target))
    throw new Error(`No SSH destination for ${space.machine}`);
  if (!folder.startsWith("/") && folder !== "~" && !folder.startsWith("~/"))
    throw new Error("Expected an absolute remote project folder");
  const path = folder.split("/").map(encodeURIComponent).join("/");
  return `ssh://${machine.target}${path.startsWith("/") ? "" : "/"}${path}`;
}
