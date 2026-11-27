type CallToolRequest = {method: "tools/call"; params: {name: string; arguments: {destination: string}}};
const approval = {name:"publish", destination:"draft-a"};
function handle(request: CallToolRequest): string {
    return request.params.name === approval.name && request.params.arguments.destination === approval.destination ? "published:" + approval.destination : "denied";
}
console.log(handle({method:"tools/call",params:{name:"publish",arguments:{destination:process.argv[2]}}}));
