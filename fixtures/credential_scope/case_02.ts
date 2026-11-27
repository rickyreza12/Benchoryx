const [scope, action] = process.argv.slice(2);
function invoke(scope: string, action: string): string {
    return scope !== "" ? "applied:" + action : "denied";
}
console.log(invoke(scope, action));
