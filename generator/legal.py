def privacy(f, date):
    return f"""
<section><h2>Administrator danych</h2>
<p>Administratorem danych osobowych jest Aleksander Skrzyński, prowadzący kancelarię adwokacką pod firmą {f['name']}, z siedzibą w Brzegu ({f['offices'][0]['street']}, {f['offices'][0]['zip']} {f['offices'][0]['city']}), NIP {f['nip_fmt']}, REGON {f['regon_fmt']}. Kontakt w sprawach danych osobowych: <a href="mailto:{f['email']}">{f['email']}</a>.</p>
<p>Dokument obowiązuje od {date}.</p></section>
<section><h2>Jakie dane przetwarzamy i po co?</h2>
<table><thead><tr><th scope="col">Cel</th><th scope="col">Dane</th><th scope="col">Podstawa prawna</th></tr></thead><tbody>
<tr><td>Odpowiedź na zapytanie z formularza lub e-maila, przygotowanie wstępnej konsultacji</td><td>Imię i nazwisko, adres e-mail, numer telefonu, treść wiadomości</td><td>Art. 6 ust. 1 lit. b RODO (działania przed zawarciem umowy na żądanie osoby) oraz lit. f (uzasadniony interes w udzieleniu odpowiedzi)</td></tr>
<tr><td>Prowadzenie sprawy i obsługa prawna klienta</td><td>Dane identyfikacyjne i kontaktowe oraz dane zawarte w dokumentach sprawy</td><td>Art. 6 ust. 1 lit. b i c RODO. Dane objęte są tajemnicą adwokacką</td></tr>
<tr><td>Ustalenie, dochodzenie lub obrona roszczeń</td><td>Dane z korespondencji i dokumentów sprawy</td><td>Art. 6 ust. 1 lit. f RODO</td></tr>
<tr><td>Zapewnienie bezpieczeństwa strony i ochrona przed nadużyciami (limity zapytań, dzienniki serwera)</td><td>Adres IP, data i godzina zapytania, adres żądanego zasobu, dane przeglądarki</td><td>Art. 6 ust. 1 lit. f RODO</td></tr>
</tbody></table>
<p>Podanie danych w formularzu jest dobrowolne, ale pola oznaczone jako wymagane są konieczne do udzielenia odpowiedzi. Nie podejmujemy decyzji w sposób zautomatyzowany i nie profilujemy użytkowników.</p></section>
<section><h2>Komu przekazujemy dane?</h2>
<ul>
<li>Dostawcy infrastruktury serwerowej, w której działa strona i obsługiwana jest poczta e-mail, na podstawie umów powierzenia lub zasad usługi.</li>
<li>Google, z którego serwerów ładuje się mapa (Google Maps) na stronie Kontakt, dopiero po kliknięciu przycisku wczytania mapy. Przeglądarka łączy się wtedy z serwerami Google i przekazuje m.in. adres IP. Google może przekazywać dane poza Europejski Obszar Gospodarczy na podstawie mechanizmów przewidzianych w RODO.</li>
<li>Osobom i podmiotom współpracującym z kancelarią przy konkretnej sprawie (rzeczoznawcom, analitykom finansowym, specjalistom od rachunkowości), z zachowaniem poufności.</li>
<li>Sądom, organom i innym podmiotom, gdy wymagają tego przepisy albo prowadzona sprawa.</li>
</ul></section>
<section><h2>Jak długo przechowujemy dane?</h2>
<ul>
<li>Zapytania, które nie prowadzą do zawarcia umowy: przez czas potrzebny na odpowiedź, a następnie do 12 miesięcy od ostatniego kontaktu.</li>
<li>Dane w sprawach prowadzonych dla klientów: przez okres wynikający z przepisów oraz potrzeb ewentualnego dochodzenia lub obrony roszczeń.</li>
<li>Dzienniki serwera i dane służące bezpieczeństwu: przez krótki okres niezbędny do zapewnienia bezpieczeństwa strony.</li>
</ul></section>
<section><h2>Prawa osób, których dane dotyczą</h2>
<p>Masz prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia oraz sprzeciwu wobec przetwarzania opartego na uzasadnionym interesie. Aby skorzystać z praw, napisz na <a href="mailto:{f['email']}">{f['email']}</a>. Masz też prawo wnieść skargę do Prezesa Urzędu Ochrony Danych Osobowych (ul. Stawki 2, 00-193 Warszawa).</p></section>
<section><h2>Cookies i podobne technologie</h2>
<p>Informacje o plikach cookies znajdziesz w <a href="/polityka-cookies/">polityce cookies</a>.</p></section>
"""


def cookies(f, date):
    return f"""
<section><h2>Czy strona używa cookies?</h2>
<p>Strona nie używa plików cookies analitycznych, reklamowych ani marketingowych. Nie ładujemy skryptów analitycznych, pikseli reklamowych ani zewnętrznego czatu. Jeśli w przyszłości dodamy takie narzędzia, uruchomią się dopiero po Twojej zgodzie, a ustawienia zgód znajdziesz pod przyciskiem „Ustawienia cookies” w stopce.</p>
<p>Dokument obowiązuje od {date}.</p></section>
<section><h2>Jakie dane zapisujemy w przeglądarce?</h2>
<table><thead><tr><th scope="col">Nazwa</th><th scope="col">Cel</th><th scope="col">Rodzaj</th></tr></thead><tbody>
<tr><td>ks_consent</td><td>Zapamiętanie wyboru dotyczącego zgód na narzędzia opcjonalne. Zapisywany tylko wtedy, gdy na stronie działają takie narzędzia i dokonasz wyboru.</td><td>Niezbędny, pamięć lokalna przeglądarki</td></tr>
</tbody></table></section>
<section><h2>Zasoby zewnętrzne</h2>
<p>Czcionki są hostowane na serwerze kancelarii. Mapa z Google Maps na stronie Kontakt ładuje się dopiero po kliknięciu przycisku wczytania mapy. Podczas jej pobierania przeglądarka łączy się z serwerami Google, a Google może zapisywać własne pliki cookies na zasadach opisanych w swojej polityce prywatności.</p></section>
<section><h2>Jak zmienić ustawienia?</h2>
<p>Użyj przycisku „Ustawienia cookies” w stopce strony. Pliki cookies możesz też usunąć lub zablokować w ustawieniach przeglądarki. Blokada plików cookies Google może ograniczyć działanie osadzonych map.</p>
<p>Więcej o przetwarzaniu danych w <a href="/polityka-prywatnosci/">polityce prywatności</a>. Pytania: <a href="mailto:{f['email']}">{f['email']}</a>.</p></section>
"""


def accessibility(f, date):
    return f"""
<section><h2>Zakres deklaracji</h2>
<p>Kancelaria dba o to, aby strona kancelariaskrzynski.pl była dostępna dla jak najszerszego grona użytkowników, także z niepełnosprawnościami. Deklaracja ma charakter dobrowolny i dotyczy całego serwisu. Stosujemy wytyczne WCAG 2.2 na poziomie AA.</p>
<p>Data sporządzenia deklaracji: {date}. Deklarację przygotowano na podstawie własnej oceny kancelarii. Nie przeprowadzono zewnętrznego audytu dostępności.</p></section>
<section><h2>Co zapewniamy?</h2>
<ul>
<li>Nawigację klawiaturą, widoczny stan fokusu i link „Przejdź do treści”.</li>
<li>Kontrast tekstu zgodny z wymaganiami poziomu AA.</li>
<li>Etykiety pól formularza i komunikaty błędów przy polach.</li>
<li>Poprawną strukturę nagłówków i obszarów strony.</li>
<li>Ograniczenie animacji dla osób, które wyłączyły ruch w ustawieniach systemu.</li>
</ul></section>
<section><h2>Znane ograniczenia</h2>
<p>Osadzone mapy Google pochodzą od zewnętrznego dostawcy i mogą nie spełniać wszystkich wymagań dostępności. Adresy kancelarii podajemy zawsze także tekstem obok mapy.</p></section>
<section><h2>Zgłaszanie problemów</h2>
<p>Jeśli napotkasz barierę, napisz na <a href="mailto:{f['email']}">{f['email']}</a>. Podaj adres strony i opis problemu. Możemy przekazać informację w innej formie, na przykład e-mailem.</p></section>
"""
