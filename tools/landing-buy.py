#!/usr/bin/env python3
"""販売ページ（17言語）の価格の節に、購入ボタン・決済の説明・買えない国の注記を入れ直す。

購入ページの URL は引数で渡す（無ければ仮の https://buy.stripe.com/REPLACE_ME）。
<!-- buy --> … <!-- /buy --> の間を毎回作り直すので、何度実行してもよい。
使い方: python3 -I tools/landing-buy.py [https://buy.stripe.com/…]
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = sys.argv[1] if len(sys.argv) > 1 else 'https://buy.stripe.com/REPLACE_ME'
if not URL.startswith('https://'):
    sys.exit('URL must be https')

# フォルダ → (ボタン, 決済の説明, 買えない国)。国は Stripe Managed Payments の対象外（2026-12-19 に確認）
T = {
    'en': ('Buy Pro', 'Checkout is handled by Stripe; your statement shows “Link”. Your license key appears right after payment and is emailed to you. It is checked on your Mac, offline.',
           'Pro cannot be purchased from China, Russia, Cuba, Iran, North Korea, Syria, Kosovo, Ascension Island or Tristan da Cunha (a payment-provider restriction). The free meter works everywhere.'),
    '': ('Pro を購入する', 'お支払いは Stripe が扱い、明細には「Link」と表示されます。ライセンスキーは支払いの直後に画面に表示され、メールでも届きます。確認はお使いの Mac の中だけで行います。',
         '中国、ロシア、キューバ、イラン、北朝鮮、シリア、コソボ、アセンション島、トリスタンダクーニャからは Pro を購入できません（決済サービスの制限）。無料のメーターはどこでも使えます。'),
    'zh-Hans': ('购买 Pro', '付款由 Stripe 处理，账单上显示为“Link”。付款后会立即显示许可证密钥，并发送到你的邮箱。密钥只在你的 Mac 上离线验证。',
                '受支付服务商限制，中国大陆、俄罗斯、古巴、伊朗、朝鲜、叙利亚、科索沃、阿森松岛和特里斯坦-达库尼亚无法购买 Pro。免费的计量器在任何地区都可使用。'),
    'zh-Hant': ('購買 Pro', '付款由 Stripe 處理，帳單上會顯示「Link」。付款後會立即顯示授權金鑰，並寄到你的電子郵件。金鑰只在你的 Mac 上離線驗證。',
                '受金流服務限制，中國大陸、俄羅斯、古巴、伊朗、北韓、敘利亞、科索沃、亞森欣島與特里斯坦達庫尼亞無法購買 Pro。免費的計量器在任何地區都能使用。'),
    'ko': ('Pro 구매', '결제는 Stripe가 처리하며, 명세서에는 “Link”로 표시됩니다. 라이선스 키는 결제 직후 화면에 표시되고 이메일로도 전송됩니다. 키는 Mac에서 오프라인으로 확인됩니다.',
           '결제 서비스의 제한으로 중국, 러시아, 쿠바, 이란, 북한, 시리아, 코소보, 어센션섬, 트리스탄다쿠냐에서는 Pro를 구매할 수 없습니다. 무료 미터는 어디서나 사용할 수 있습니다.'),
    'de': ('Pro kaufen', 'Die Zahlung wickelt Stripe ab; auf Ihrer Abrechnung erscheint „Link“. Ihr Lizenzschlüssel wird direkt nach der Zahlung angezeigt und per E-Mail zugeschickt. Er wird offline auf Ihrem Mac geprüft.',
           'Aus China, Russland, Kuba, Iran, Nordkorea, Syrien, dem Kosovo, Ascension und Tristan da Cunha kann Pro nicht gekauft werden (Einschränkung des Zahlungsanbieters). Die kostenlose Anzeige funktioniert überall.'),
    'fr': ('Acheter Pro', 'Le paiement est géré par Stripe ; votre relevé indique « Link ». Votre clé de licence s’affiche juste après le paiement et vous est envoyée par e-mail. Elle est vérifiée sur votre Mac, hors ligne.',
           'Pro ne peut pas être acheté depuis la Chine, la Russie, Cuba, l’Iran, la Corée du Nord, la Syrie, le Kosovo, l’île de l’Ascension ou Tristan da Cunha (restriction du prestataire de paiement). La jauge gratuite fonctionne partout.'),
    'es': ('Comprar Pro', 'El pago lo gestiona Stripe; en tu extracto aparecerá «Link». Tu clave de licencia se muestra justo después del pago y te llega por correo. Se verifica en tu Mac, sin conexión.',
           'Pro no se puede comprar desde China, Rusia, Cuba, Irán, Corea del Norte, Siria, Kosovo, la isla Ascensión ni Tristán de Acuña (restricción del proveedor de pagos). El medidor gratuito funciona en todas partes.'),
    'pt-BR': ('Comprar o Pro', 'O pagamento é processado pela Stripe; na sua fatura aparece “Link”. Sua chave de licença aparece logo após o pagamento e também é enviada por e-mail. Ela é verificada no seu Mac, offline.',
              'O Pro não pode ser comprado na China, Rússia, Cuba, Irã, Coreia do Norte, Síria, Kosovo, Ilha de Ascensão e Tristão da Cunha (restrição do provedor de pagamentos). O medidor gratuito funciona em qualquer lugar.'),
    'it': ('Acquista Pro', 'Il pagamento è gestito da Stripe; nell’estratto conto compare “Link”. La chiave di licenza appare subito dopo il pagamento e ti arriva anche via email. Viene verificata sul tuo Mac, offline.',
           'Pro non può essere acquistato da Cina, Russia, Cuba, Iran, Corea del Nord, Siria, Kosovo, Isola di Ascensione e Tristan da Cunha (limite del fornitore di pagamenti). Il misuratore gratuito funziona ovunque.'),
    'nl': ('Pro kopen', 'De betaling loopt via Stripe; op je afschrift staat „Link”. Je licentiesleutel verschijnt direct na de betaling en wordt ook gemaild. Hij wordt offline op je Mac gecontroleerd.',
           'Pro kan niet worden gekocht vanuit China, Rusland, Cuba, Iran, Noord-Korea, Syrië, Kosovo, Ascension of Tristan da Cunha (beperking van de betaalprovider). De gratis meter werkt overal.'),
    'pl': ('Kup Pro', 'Płatność obsługuje Stripe; na wyciągu pojawi się „Link”. Klucz licencyjny wyświetli się zaraz po płatności i przyjdzie też e-mailem. Jest sprawdzany na Twoim Macu, offline.',
           'Pro nie można kupić z Chin, Rosji, Kuby, Iranu, Korei Północnej, Syrii, Kosowa, Wyspy Wniebowstąpienia ani Tristan da Cunha (ograniczenie operatora płatności). Darmowy licznik działa wszędzie.'),
    'ru': ('Купить Pro', 'Оплату обрабатывает Stripe; в выписке будет указано «Link». Лицензионный ключ появится сразу после оплаты и придёт на почту. Он проверяется на вашем Mac без подключения к интернету.',
           'Pro нельзя купить из Китая, России, Кубы, Ирана, КНДР, Сирии, Косово, острова Вознесения и Тристан-да-Кунья (ограничение платёжного сервиса). Бесплатный счётчик работает везде.'),
    'uk': ('Купити Pro', 'Оплату обробляє Stripe; у виписці буде вказано «Link». Ліцензійний ключ з’явиться одразу після оплати й надійде на пошту. Він перевіряється на вашому Mac без підключення до інтернету.',
           'Pro не можна купити з Китаю, Росії, Куби, Ірану, КНДР, Сирії, Косова, острова Вознесіння та Тристан-да-Кунья (обмеження платіжного сервісу). Безкоштовний лічильник працює всюди.'),
    'tr': ('Pro satın al', 'Ödemeyi Stripe yönetir; ekstrenizde “Link” görünür. Lisans anahtarınız ödemeden hemen sonra gösterilir ve e-postayla da gönderilir. Mac’inizde çevrimdışı doğrulanır.',
           'Ödeme sağlayıcısının kısıtlaması nedeniyle Pro; Çin, Rusya, Küba, İran, Kuzey Kore, Suriye, Kosova, Ascension Adası ve Tristan da Cunha’dan satın alınamaz. Ücretsiz sayaç her yerde çalışır.'),
    'vi': ('Mua Pro', 'Thanh toán do Stripe xử lý; sao kê của bạn sẽ hiển thị “Link”. Khóa bản quyền hiện ngay sau khi thanh toán và được gửi qua email. Khóa được kiểm tra ngoại tuyến trên máy Mac của bạn.',
           'Do giới hạn của nhà cung cấp thanh toán, không thể mua Pro từ Trung Quốc, Nga, Cuba, Iran, Triều Tiên, Syria, Kosovo, đảo Ascension và Tristan da Cunha. Đồng hồ đo miễn phí dùng được ở mọi nơi.'),
    'id': ('Beli Pro', 'Pembayaran diproses oleh Stripe; di rekening Anda akan tertulis “Link”. Kunci lisensi muncul segera setelah pembayaran dan juga dikirim lewat email. Kunci diperiksa secara offline di Mac Anda.',
           'Pro tidak dapat dibeli dari Tiongkok, Rusia, Kuba, Iran, Korea Utara, Suriah, Kosovo, Pulau Ascension, dan Tristan da Cunha (pembatasan penyedia pembayaran). Meter gratis bisa dipakai di mana saja.'),
}


def main():
    for folder, (buy, pay, countries) in T.items():
        p = ROOT / folder / 'index.html' if folder else ROOT / 'index.html'
        if not p.exists():
            continue
        s = re.sub(r'\n?<!-- buy -->.*?<!-- /buy -->', '', p.read_text(), flags=re.S)
        i = s.index('<section id="price">')
        j = s.index('</div>\n</section>', i)
        block = (f'\n<!-- buy --><p><a class="buy" href="{html.escape(URL)}">{html.escape(buy)}</a></p>'
                 f'\n<p class="note">{html.escape(pay)}</p>\n<p class="note">{html.escape(countries)}</p><!-- /buy -->\n')
        s = s[:j].rstrip('\n') + block + s[j:]
        p.write_text(s)
        print(folder or 'ja', end=' ')
    print()


if __name__ == '__main__':
    main()
