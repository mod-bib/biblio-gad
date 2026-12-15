const divCase1 = document.getElementById("case-1-sec")
const divCase2 = document.getElementById("case-2-sec")

const btnVolumi = document.getElementById("button-volumi")
const btnContributi = document.getElementById("button-contributi")

const divVolumi = document.getElementById("div-volumi")
const divContributi = document.getElementById("div-contributi")


document.addEventListener("DOMContentLoaded", (event) => {
   // show volumes section
   btnVolumi.addEventListener("click", () => {
      showVolumesSec()
   })
   // show publication section
   btnContributi.addEventListener("click", () => {
      showContributesSec()
   })

   function showVolumesSec() {
      console.log("Volumes button has been clicked")
      divVolumi.classList.remove("d-none");
      divContributi.classList.add("d-none");
    } 
   function showContributesSec() {
      console.log("Contributes button has been clicked")
      divVolumi.classList.add("d-none");
      divContributi.classList.remove("d-none");
   }

   const jsonRequest = new Request("data/sample_data_context.json");

   fetch(jsonRequest)
      .then((response) => response.json())
      .then((data) => {
         //console.log("JSON data fetched")

         // div for work buttons
         const workDiv = document.createElement("div");
         workDiv.setAttribute("class", "work-div");
         // div for publication boxes
         const pubDiv = document.createElement("div");
         pubDiv.setAttribute("class", "pub-div");
         // title array (to sort boxes later)
         var pubArray = []
         var positionMap = new Map();
         var position = ""

         // Create a fast lookup map of all nodes in @graph by their @id
         const entityMap = new Map();
         data["@graph"].forEach(node => {
            if (node["@id"]) {
               entityMap.set(node["@id"], node);
            }
         });

         // Helper to extract a human-readable label from any target node
         function getReadableLabel(node, fallbackUri) {
            if (!node) return fallbackUri.split(/[#/:]/).pop(); // Fallback to URI slug
   
            // Check common label predicates in order of preference
            return node["pribibo:hasTitle"] || node["rdfs:label"] || node["pribibo:hasName"] || node["@id"].split(/[#/:]/).pop();
         }


         // display works and publications
         for (let i = 0; i < data["@graph"].length; i++) {
            // isolate type to extract class information
            var entityType = data["@graph"][i]["@type"]
            // check whether type is a string, an array or undefined
            if (typeof entityType === 'string' || entityType instanceof String) {
               var classInfo = entityType.split("/").pop()
            }
            if (typeof entityType === 'object' || entityType instanceof Array) {
               for (const uri of entityType) {
                  var classInfo = entityType[0].split("/").pop()
               }
            }
            else {
               console.log("Type is not defined")
            }
            
            // extract entity id
            var entityId = data["@graph"][i]["@id"].split("/").pop()

            // take the expression of the first contribution in volume
            var re = /^expression_\w{3,}_princeps$/;
            if (re.test(entityId)) {
               position = data["@graph"][i]["pribibo:hasPosition"]
               var realises = data["@graph"][i]["lrmoo:R3i_realises"]
               //console.log("realises:", realises)
               var workEntity = realises["@id"]
               // extract the title information where the id has value workEntity
               var workNode = data["@graph"].find(function(node){
                  return node["@id"] === workEntity;
               })
               var workTitle = workNode ? workNode["pribibo:hasTitle"] : undefined;
               if (workTitle !== undefined){
                  positionMap.set(workTitle, position)
               }
               //console.log("The position map:", positionMap) //"0": {work => n}
            }
               

            // exclusion lists (for publication components)
            var excludedWorks = ["work_notte_di_luna_2", "work_la_centrale_di_cornigliano", "work_la", "work_ns"]
            var sourceWorks = ["work_fulmine", "work_ri", "work_cdd"]
            var excludedPublications = ["publicationcomponent_notte_di_luna_1989", "publicationcomponent_notte_di_luna_1971", "publication_ns_1971", "publicationcomponent_la_centrale_di_cornigliano_1953", "publicationcomponent_la_centrale_di_cornigliano_1986", "publicationcomponent_la_centrale_di_cornigliano_1993"]
            var excludedExpressions = ["expression_notte_di_luna_incompiuti", "expression_la_centrale_di_cornigliano"]
            var sortedTitles = []
            
            // display work buttons
            if (classInfo == "F1_Work" && !excludedWorks.includes(entityId) && !sourceWorks.includes(entityId)) {
               // sort by order of appearance in the collection (hasPosition value) and create map to use later for sorting publications
               // If positionMap is a JS Map: entries are [title, position]
               const entries = positionMap instanceof Map ? Array.from(positionMap.entries()) : Object.entries(positionMap);
               //console.log("Entries", entries)
               sortedTitles = entries.sort((a, b) => Number(a[1]) - Number(b[1])).map(([title]) => title);

               //console.log("sorted titles", sortedTitles); // length: 10

               // remove children to avoid duplication
               while (workDiv.firstChild) {
                  workDiv.removeChild(workDiv.firstChild);
               }

               for (const title of sortedTitles) {
                  const btn = document.createElement("button");
                  btn.textContent = title;
                  workDiv.appendChild(btn);
               }
               divContributi.appendChild(workDiv);
            }
   }  
})
   .catch(console.error);
});