function play(move){
fetch('/play_rps',{
method:'POST',
headers:{'Content-Type':'application/json'},
body:JSON.stringify({move:move})
})
.then(res=>res.json())
.then(data=>{
let ai = data.ai;
let r = document.getElementById('result');
r.classList.add('floating');
if(move === ai) r.innerText = '😐 Draw! AI chose ' + ai;
else if((move==='rock'&&ai==='scissors')||(move==='paper'&&ai==='rock')||(move==='scissors'&&ai==='paper'))
r.innerText = '🎉 YOU WIN! AI chose ' + ai;
else r.innerText = '💀 YOU LOSE! AI chose ' + ai;
});
}