function add(){
    fetch("/add", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({
            company: company.value,
            type: type.value,
            material: material.value,
            quantity: quantity.value,
            city: city.value,
            lat: lat.value,
            lon: lon.value,
            price: price.value
        })
    }).then(r=>r.json()).then(d=>alert(d.msg))
}

function match(){
    fetch("/match", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({
            material: material.value,
            city: city.value,
            lat: lat.value,
            lon: lon.value
        })
    })
    .then(r=>r.json())
    .then(data=>{
        let html="";
        data.forEach(c=>{
            html += `<div class="card">${c.company} | ${c.city} | Score:${c.score}</div>`;
        });
        output.innerHTML = html;
    })
}

function deal(){
    fetch("/deal", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({
            seller: company.value,
            buyer: "AutoMatched",
            material: material.value,
            quantity: quantity.value
        })
    }).then(r=>r.json()).then(d=>alert(d.msg))
}