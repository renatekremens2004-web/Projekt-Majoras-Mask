"""ODT dialogue, with only spelling, pagination and the specified variants changed."""
A=[
 'Sag mal, ist das hier normal, daß euer Mond ein Gesicht hat? Nicht, daß daran irgend etwas auszusetzen wäre. Ich kenne einen Planeten, auf dem die Berge Augen haben. Furchtbar unangenehm beim Picknick.',
 'Aber euer Mond... der kommt näher. Und das sollte er definitiv nicht tun.',
 'Oh, das ist interessant. Das ist sogar ausgesprochen interessant!']
E=['Die Bewohner hier essen Steine. Steine! Stell dir vor, du gehst in ein Restaurant und bestellst den Fußboden.',
 'Und sie rollen Berge hinunter. Das möchte ich auch mal ausprobieren. Vielleicht mit einem Helm. Einem schicken Helm.']
F=['Ein ganzes Volk unter Wasser. Und sie haben eine Band! Ich mag diesen Planeten immer mehr.',
 'Und dann bist da noch du. Ein kleiner Junge mit einem Schwert, einer Okarina und einer geradezu absurden Anzahl an Masken.',
 'Weißt du, ich habe schon sehr viele Menschen getroffen. Aber nur sehr wenige, die so alt aussehen, wenn man ihnen in die Augen blickt, obwohl sie noch so jung sind.']
H=['Ein ganzes Königreich, das vor langer Zeit untergegangen ist. Und trotzdem scheinen seine Bewohner nicht so recht begreifen zu wollen, daß ihre Zeit vorbei ist.',
 'Ja... das kommt mir bekannt vor. Sehr bekannt sogar.',
 'Ich habe mich geirrt. Es ist nicht der Mond, der die Zeit durcheinanderbringt. Er ist nur ein Teil davon.',
 'Irgend etwas sehr Altes und sehr Mächtiges treibt hier sein Unwesen. Und ich habe noch nicht die geringste Ahnung, was es ist. Das hasse ich.']
DIALOGUES={
 'Ah':['Oh, hallo! Ich bin der Doctor. Hübscher Hut übrigens. Hüte sind fantastisch.']+A,
 'Ad':['Oh, hallo! Ich bin der Doctor. Du bist übrigens der erste Baum, mit dem ich mich unterhalte, seit... Mittwoch, glaube ich.']+A,
 'Ao':['Oh, hallo! Ich bin der Doctor.']+A,
 'Ar':['Ah, hallo! Du bist also derjenige, der die Zeit zurückgedreht hat!',
 'Ich bin ein Time Lord. Du mußt schon ein bißchen früher aufstehen, um mich mit einer Zeitschleife zu überraschen.',
 'Eine Okarina, die die Zeit manipuliert... Und ich schleppe seit Jahrhunderten diese riesige blaue Kiste mit mir herum.',
 'Ein bißchen peinlich, wenn man darüber nachdenkt.'],
 'B':['Ich habe mich mit diesem reizenden alten Herrn unterhalten. Der Mond bewegt sich auf diesen Planeten zu. Aber nicht entlang einer natürlichen Umlaufbahn.',
 'Als würde ihn jemand herunterziehen. Monde tun so etwas nicht. Zumindest nicht freiwillig.'],
 'C':['Faszinierender Ort, diese Stadt. Ein gigantischer Mond droht auf ihre Köpfe zu fallen und die Menschen organisieren ein Fest. Ich mag Menschen. Sie sind vollkommen verrückt.'],
 'D':['Seltsam. Sehr, sehr seltsam. Meine TARDIS weigert sich, diesen Ort zu verlassen.',
 'Irgend etwas hat sich in der Zeit verfangen. Wie eine Schallplatte mit einem Kratzer. Kennst du Schallplatten? Nein? Natürlich nicht.'],
 'Ew':E+['Aber dieser Winter... der scheint hier nicht enden zu wollen.'], 'Es':E,
 'Fp':F, 'Fg':[F[0],'Und dann bist da noch du. Irgend etwas ist ganz und gar ungewöhnlich an dir.',F[2]],
 'G':['Irgend etwas stimmt mit der Zeit hier nicht. Es ist, als würde die gesamte Welt auf einen einzigen Augenblick zulaufen. Und aus irgendeinem Grund kann ich nicht über diesen Augenblick hinausreisen.'],
 'H':H, 'Hm':H+['Musik, die die Toten vertreibt. Großartig!'],
 'I':['Normalerweise wäre das der Moment, in dem ich mir einen unglaublich cleveren Plan ausdenke, sehr schnell rede und irgendwohin renne.',
 'Aber langsam glaube ich, daß diese Geschichte gar nicht meine ist. Sie ist deine.',
 'Also los, kleiner Mann. Überrasche das Universum.'],
 'J':['Da oben ist jemand. Ein Kind mit einer Maske. Du kennst ihn, nicht wahr?',
 'Dann solltest du wohl mit ihm reden. Und falls du einen Plan hast, wäre jetzt ein ausgesprochen guter Zeitpunkt dafür.'],
 'W':['Entschuldige, ich muß kurz etwas überprüfen.']}
KEYS=list(DIALOGUES)
