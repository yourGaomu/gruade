
document.querySelectorAll('pre').forEach(function (pre) {
  var b = document.createElement('button');
  b.className = 'copy'; b.type = 'button'; b.textContent = '复制';
  b.addEventListener('click', function () {
    var t = pre.querySelector('code').innerText;
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () {
      b.textContent = '已复制'; setTimeout(function () { b.textContent = '复制'; }, 1500);
    }, function () {
      var r = document.createRange(); r.selectNodeContents(pre.querySelector('code'));
      var s = getSelection(); s.removeAllRanges(); s.addRange(r);
    });
  });
  pre.appendChild(b);
});
