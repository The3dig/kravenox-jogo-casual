// Instalar o jogo como aplicativo, direto do site. O Chrome do Android avisa
// quando dá para instalar; no iPhone é pelo botão Compartilhar, e o jogo explica.
(function () {
	window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); window.kxInstala = e; });
	window.addEventListener('appinstalled', function () { window.kxInstala = null; });
	// '' = já é aplicativo, ou não dá; 'sim' = tem o botão do Chrome; 'iphone' = passo a passo
	window.kxComoInstalar = function () {
		if (navigator.standalone === true || ['standalone', 'fullscreen', 'minimal-ui'].some(function (m) { return matchMedia('(display-mode: ' + m + ')').matches; })) return '';
		if (window.kxInstala) return 'sim';
		var u = navigator.userAgent;
		return /iPhone|iPod|iPad/.test(u) && !/FBAN|FBAV|Instagram|Line\//.test(u) ? 'iphone' : '';
	};
})();
