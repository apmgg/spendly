const $ = (id) => document.getElementById(id);
const won = (amount) => `${new Intl.NumberFormat('ko-KR').format(amount)}원`;

function render(data) {
  $('mode').textContent = data.mode === 'chatkhu' ? 'ChatKHU' : '로컬 데모';
  $('mode').hidden = false;
  $('total').textContent = won(data.total);
  $('empty').hidden = data.expenses.length > 0;
  $('empty').textContent = '아직 기록된 지출이 없습니다.';
  $('table').hidden = !data.expenses.length;
  $('rows').replaceChildren(...data.expenses.slice().reverse().map((expense) => {
    const row = document.createElement('tr');
    for (const value of [expense.item, expense.category, won(expense.amount)]) {
      row.insertCell().textContent = value;
    }
    return row;
  }));
}

async function request(options) {
  const response = await fetch('/api/expenses', options);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : '요청을 처리하지 못했습니다.');
  return data;
}

$('example').addEventListener('click', () => {
  $('expenses').value = '버거킹 6800원\n이마트 3만4천원\n병원 1만원\n스카 결제 6만원';
  $('expenses').focus();
});
$('form').addEventListener('submit', async (event) => {
  event.preventDefault();
  $('submit').disabled = true;
  $('example').disabled = true;
  $('expenses').readOnly = true;
  $('status').classList.remove('error');
  $('status').textContent = '기록 중…';
  try {
    const data = await request({method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text:$('expenses').value})});
    render(data);
    $('form').reset();
    $('status').textContent = '지출을 기록했습니다.';
  } catch (error) {
    $('status').classList.add('error');
    $('status').textContent = error.message;
  } finally {
    $('submit').disabled = false;
    $('example').disabled = false;
    $('expenses').readOnly = false;
  }
});
// 첫 조회와 저장이 겹쳐 오래된 목록으로 화면을 덮어쓰지 않도록 합니다.
$('submit').disabled = true;
request().then(render).catch(() => {
  $('empty').textContent = '지출 내역을 불러오지 못했습니다.';
}).finally(() => { $('submit').disabled = false; });
