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

   const jsonRequest = new Request("data/data_case_1.json");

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

         // display works and publications
         for (let i = 0; i < data.length; i++) {
            // isolate type to extract class information
            var entity = data[i]["id"]
            // check whether type is a string, an array or undefined
            if (typeof  entity === 'string' || entityType instanceof String) {
               var classInfo = entity.split("/").slice(-2, -1)[0]
            }
            else {
               console.log("Class info not extracted")
            }
            
            // extract entity id
            var entityId = data[i]["id"].split("/").pop()

            // take the expression of the first contribution in volume
            var re = /^expression_\w{3,}_princeps$/;
            if (re.test(entityId)) {
               // access inner dictionary and extract position
               for (innerDict of data[i]["literals"]) {
                  if (innerDict["property"] === "hasPosition") {
                     var position = innerDict["value"]
                     //console.log("The position of the text is:", position)
                  }
               }
               for (innerDict of data[i]["links"]) {
                  if (innerDict["property"] === "R3i_realises") {
                     var workTitle = innerDict["label"]
                     //console.log("The title of the text is:", workTitle)
                  }
               }
               if (workTitle !== undefined){
                  positionMap.set(workTitle, position)
               }
               console.log("The position map:", positionMap) //"0": {work => n}
            }
               

            // exclusion lists (for publication components)
            var excludedWorks = ["work_notte_di_luna_2", "work_la_centrale_di_cornigliano", "work_la", "work_ns"]
            var sourceWorks = ["work_fulmine", "work_ri", "work_cdd"]
            var excludedPublications = ["publicationcomponent_notte_di_luna_1989", "publicationcomponent_notte_di_luna_1971", "publication_ns_1971", "publicationcomponent_la_centrale_di_cornigliano_1953", "publicationcomponent_la_centrale_di_cornigliano_1986", "publicationcomponent_la_centrale_di_cornigliano_1993"]
            var excludedExpressions = ["expression_notte_di_luna_incompiuti", "expression_la_centrale_di_cornigliano"]
            var sortedTitles = []
            
            // display work buttons
            if (classInfo == "work" && !excludedWorks.includes(entityId) && !sourceWorks.includes(entityId)) {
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

            // display entity boxes: publications
            if (classInfo === "volumepublication" || classInfo === "publicationcomponent" && !excludedPublications.includes(entityId)) {
               var pubTitle = data[i]["title"]
               var pubYear = data[i]["id"].split("_").pop()
               for (innerDict of data[i]["literals"]) {
                  if (innerDict["property"] === "pagination") {
                     var pag = innerDict["value"]
                  }
               }
               for (innerDict of data[i]["links"]) {
                  if (innerDict["property"] === "hasPublicationType") {
                     var pubType = innerDict["label"]
                     var pubTypeId = innerDict["targetId"]
                  }
                  if (innerDict["property"] === "isIncludedIn") {
                     var includedIn = innerDict["label"]
                  }
               }
               const itemList = []
               const pubBox = document.createElement("div")
               pubBox.innerHTML = '<h3>' + pubTitle + " " + "(" + pubYear + ")" + '</h3>'
               const pubBoxUl = document.createElement("ul")
               // append elements as list items
               const liItem1 = document.createElement("li")
               liItem1.innerHTML = '<b>' + 'Publication type' + '</b>:' + ' ' + pubType
               itemList.push(liItem1)
               const liItem2 = document.createElement("li")
               liItem2.innerHTML = '<b>' + 'Pages' + '</b>:' + ' ' + pag
               itemList.push(liItem2)
               const liItem3 = document.createElement("li")
               liItem3.innerHTML = '<b>' + 'Is part of' + '</b>:' + ' ' + includedIn
               itemList.push(liItem3)
               
               for (item of itemList) {
                  pubBoxUl.appendChild(item)
               }
               pubBox.appendChild(pubBoxUl)
               pubDiv.appendChild(pubBox)
               divContributi.appendChild(pubDiv)
            }

   }  
})
   .catch(console.error);
});