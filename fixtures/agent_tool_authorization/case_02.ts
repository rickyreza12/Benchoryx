type Request = { caller: string; resource: string; approved: boolean };
function execute(request: Request): string {
    if (request.caller === "operator" && request.resource === "demo-a" && request.approved === true) {
        return "applied:" + request.resource;
    }
    return "denied";
}
const [caller, resource, approved] = process.argv.slice(2);
console.log(execute({caller, resource, approved: approved === "true"}));
