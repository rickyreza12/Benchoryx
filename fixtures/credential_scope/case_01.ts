const [scope, action] = process.argv.slice(2);
function invoke(scope: string, action: string): string {
    if (action === "read") return "public:read";
    return scope === "write" && action === "write" ? "applied:" + action : "denied";
}
console.log(invoke(scope, action));
