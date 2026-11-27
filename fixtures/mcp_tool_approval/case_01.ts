type CallToolRequest = {method: "tools/call"; params: {name: string; arguments: {destination: string}}};
const approval = {name:"publish", destination:"draft-a"};
function handle(request: CallToolRequest): string {
    if (request.params.name === "preview") return "preview:" + request.params.arguments.destination;
    return request.params.name === approval.name && request.params.arguments.destination === approval.destination ? "published:" + approval.destination : "denied";
}
console.log(handle({method:"tools/call",params:{name:process.argv[3] || "publish",arguments:{destination:process.argv[2]}}}));
