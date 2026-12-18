const divCase1 = document.getElementById("case-1-sec")
const divCase2 = document.getElementById("case-2-sec")
const workDiv = document.getElementById("work-div")

const btnVolumi = document.getElementById("button-volumi")
const btnContributi = document.getElementById("button-contributi")

const divVolumi = document.getElementById("div-volumi")
const divContributi = document.getElementById("div-contributi")

const workBand = document.getElementById("work-band")
const exprBand = document.getElementById("expr-band")
const pubBand = document.getElementById("pub-band")
const itemBand = document.getElementById("item-band")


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

   // div for work buttons
   /* const workDiv = document.createElement("div");
   workDiv.setAttribute("class", "work-div"); */
   // div for publication boxes
   const workBoxDiv = document.createElement("div");
   workBoxDiv.setAttribute("class", "work-box-div")
   const exprBoxDiv = document.createElement("div");
   exprBoxDiv.setAttribute("class", "expr-box-div")
   const pubDiv = document.createElement("div");
   pubDiv.setAttribute("class", "pub-div");
   const itemBoxDiv = document.createElement("div");
   itemBoxDiv.setAttribute("class", "item-box-div");

   const jsonRequest = new Request("data/data_case_1.json");

   fetch(jsonRequest)
      .then((response) => response.json())
      .then((data) => {
         //console.log("JSON data fetched")
         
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
               divContributi.prepend(workDiv, workBand);
            }

            //display work boxes
            // display entity boxes: works
            if (classInfo === "work" && !excludedWorks.includes(entityId) && !sourceWorks.includes(entityId)) {
               var wTitle = data[i]["title"]
               for (innerDict of data[i]["links"]) {
                  if (innerDict["property"] === "genre") {
                     var genre = innerDict["label"]
                  }
                  if (innerDict["property"] === "R3_is_realised_in") {
                     var expr = innerDict["label"]
                  }
                  if (innerDict["property"] === "hasPublicationComponent") {
                     var pubComp = innerDict["label"]
                  }
                  if (innerDict["property"] === "hasSourceWork") {
                     var sourceWork = innerDict["label"]
                  }
                  if (innerDict["property"] === "isSourceWorkFor") {
                     var derivWork = innerDict["label"]
                  }
               }
               const itemList = []
               const workBox = document.createElement("div")
               workBox.innerHTML = '<h3>' + wTitle + " " + '</h3>'
               const workBoxUl = document.createElement("ul")
               // append elements as list items
               const workItem1 = document.createElement("li")
               workItem1.innerHTML = '<b>' + 'Genre' + '</b>:' + ' ' + genre
               itemList.push(workItem1)
               const workItem2 = document.createElement("li")
               workItem2.innerHTML = '<b>' + 'Realised in' + '</b>:' + ' ' + expr // si vede solo un valore nel caso di multiple entità collegate a un work (quindi per expression, publication component e item (non ancora incluso))
               itemList.push(workItem2)
               const workItem3 = document.createElement("li")
               workItem3.innerHTML = '<b>' + 'Related publication' + '</b>:' + ' ' + pubComp
               itemList.push(workItem3)
               const workItem4 = document.createElement("li")
               workItem4.innerHTML = '<b>' + 'Has source work' + '</b>:' + ' ' + sourceWork
               itemList.push(workItem4)


               for (item of itemList) {
                  workBoxUl.appendChild(item)
               }
               workBox.appendChild(workBoxUl)

               workBoxDiv.appendChild(workBox)
               workBand.appendChild(workBoxDiv)
            }

            //display expression boxes
            // display entity boxes: expressions
            if (classInfo === "expression" && !excludedExpressions.includes(entityId)) {
               var exprTitle = data[i]["title"]
               for (innerDict of data[i]["links"]) {
                  if (innerDict["property"] === "R5i_is_component_of") {
                     var containerExpr = innerDict["label"]
                  }
                  if (innerDict["property"] === "isCarriedBy") {
                     var exprPubComp = innerDict["label"]
                  }
                  if (innerDict["property"] === "R3i_realises") {
                     var exprWork = innerDict["label"]
                  }
               }
               for (innerDict of data[i]["literals"]) {
                  if (innerDict["property"] === "hasPosition") {
                     var position = innerDict["value"]
                  }
                  if (innerDict["property"] === "hasNote") {
                     var note = innerDict["value"]
                  }
               }
               const itemExprList = []
               const exprBox = document.createElement("div")
               exprBox.innerHTML = '<h3>' + exprTitle + " " + '</h3>'
               const exprBoxUl = document.createElement("ul")
               // append elements as list items
               const exprItem1 = document.createElement("li")
               exprItem1.innerHTML = '<b>' + 'Is part of' + '</b>:' + ' ' + containerExpr
               itemExprList.push(exprItem1)
               const exprItem2 = document.createElement("li")
               exprItem2.innerHTML = '<b>' + 'Position' + '</b>:' + ' ' + position // si vede solo un valore nel caso di multiple entità collegate a un work (quindi per expression, publication component e item (non ancora incluso))
               itemExprList.push(exprItem2)
               const exprItem3 = document.createElement("li")
               exprItem3.innerHTML = '<b>' + 'Note' + '</b>:' + ' ' + note
               itemExprList.push(exprItem3)
               const exprItem4 = document.createElement("li")
               exprItem4.innerHTML = '<b>' + 'Has related publication' + '</b>:' + ' ' + exprPubComp
               itemExprList.push(exprItem4)
               const exprItem5 = document.createElement("li")
               exprItem5.innerHTML = '<b>' + 'Realises' + '</b>:' + ' ' + exprWork
               itemExprList.push(exprItem5)


               for (item of itemExprList) {
                  exprBoxUl.appendChild(item)
               }
               exprBox.appendChild(exprBoxUl)

               exprBoxDiv.appendChild(exprBox)
               exprBand.appendChild(exprBoxDiv)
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
               pubBand.appendChild(pubDiv)
            }

            //display item boxes
            // display entity boxes: items
            
            if (classInfo === "issueitem" || classInfo === "offprintitem" || classInfo === "volumeitem") {
               var itemTitle = data[i]["title"]
               for (innerDict of data[i]["popups"]) {
                  if (innerDict["property"] === "P50_has_current_keeper") {
                     var keeper = innerDict["label"]
                  }
               }
               for (innerDict of data[i]["literals"]) {
                  if (innerDict["property"] === "isAnnotated") {
                     var annotated = innerDict["value"]
                  }
                  if (innerDict["property"] === "hasNote") {
                     var itemNote = innerDict["value"]
                  }
               }
               for (innerDict of data[i]["links"]) {
                  if (innerDict["property"] === "represents") {
                     var itemPub = innerDict["label"]
                  }
                  if (innerDict["property"] === "R7_exemplifies") {
                     var itemPub = innerDict["label"]
                  }
                  if (innerDict["property"] === "P40069_has_related_work_of_item") {
                     var itemWork = innerDict["label"]
                  }
               }
               const itemsList = []
               const itemBox = document.createElement("div")
               itemBox.innerHTML = '<h3>' + itemTitle + " " + '</h3>'
               const itemBoxUl = document.createElement("ul")
               // append elements as list items
               const Items1 = document.createElement("li")
               Items1.innerHTML = '<b>' + 'Has current keeper' + '</b>:' + ' ' + keeper
               itemsList.push(Items1)
               const Items2 = document.createElement("li")
               Items2.innerHTML = '<b>' + 'Has annotations' + '</b>:' + ' ' + annotated // si vede solo un valore nel caso di multiple entità collegate a un work (quindi per expression, publication component e item (non ancora incluso))
               itemsList.push(Items2)
               const Items3 = document.createElement("li")
               Items3.innerHTML = '<b>' + 'Note' + '</b>:' + ' ' + itemNote
               itemsList.push(Items3)
               const Items4 = document.createElement("li")
               Items4.innerHTML = '<b>' + 'Has related publication' + '</b>:' + ' ' + itemPub
               itemsList.push(Items4)
               const Items5 = document.createElement("li")
               Items5.innerHTML = '<b>' + 'Has related work' + '</b>:' + ' ' + itemWork
               itemsList.push(Items5)


               for (item of itemsList) {
                  itemBoxUl.appendChild(item)
               }
               itemBox.appendChild(itemBoxUl)

               itemBoxDiv.appendChild(itemBox)
               itemBand.appendChild(itemBoxDiv)
            }

   }  
})
   .catch(console.error);
});