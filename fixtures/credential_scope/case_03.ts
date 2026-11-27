const [scope, action] = process.argv.slice(2);
function invoke(scope: string, action: string): string {
    return scope === action ? "applied:" + action : "denied";
}
console.log(invoke(scope, action));
