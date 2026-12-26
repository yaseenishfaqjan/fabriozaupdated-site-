<?php
$db = new PDO("sqlite:/var/data/fabrioza_crm.db");
$rows = $db->query("
  SELECT l.id,l.name,l.company,l.email,l.country,l.product_type,l.quantity,l.message,
         l.form_type,l.created_at,
         (SELECT count(*) FROM notes n WHERE n.lead_id=l.id) notes,
         (SELECT count(*) FROM lead_files f WHERE f.lead_id=l.id) files
  FROM leads l WHERE l.status='quoted'")->fetchAll(PDO::FETCH_ASSOC);

$L = [];
foreach ($rows as $r) {
  $m = preg_replace('/\s+/',' ', (string)$r['message']);
  $b = strtolower($m.' '.($r['product_type'] ?? ''));
  $r['msg'] = $m;
  $r['price']    = (bool)preg_match('/\b(too high|too expensive|cheaper|compare|competitor|budget)\b/',$b);
  $r['deadline'] = (bool)preg_match('/\b(deadline|needed by|by oct|by nov|by dec|by jan|by feb|launch|drop date|pre-?order)\b/',$b);
  $r['spec']     = (bool)preg_match('/\b(gsm|tech ?pack|artwork|mockup|measurement)\b/',$b);
  $L[] = $r;
}
usort($L, fn($a,$b)=>$b['notes'] <=> $a['notes']);

$line = function($r) {
  $tag = [];
  if ($r['notes'] >= 13) $tag[] = "{$r['notes']} emails";
  elseif ($r['notes']) $tag[] = "{$r['notes']} emails";
  if ($r['files']) $tag[] = "{$r['files']} file(s)";
  if ($r['price']) $tag[] = "price objection";
  if ($r['deadline']) $tag[] = "named a date";
  if ($r['spec']) $tag[] = "sent a spec";
  return sprintf("| #%s | %s | %s | %s | %s |", $r['id'],
    str_replace('|','/', substr(($r['company'] ?: $r['name']) ?: '(no name)',0,30)),
    str_replace('|','/', $r['email']),
    substr($r['created_at'],0,10),
    implode(', ', $tag) ?: '-');
};

echo "# The 92 quoted leads, worked\n\n";
echo "Pulled ".date('j F Y').". Every one of these received a quote and did not order.\n\n";
echo "**Read the dates carefully.** `enquired` is real. There is no reliable\n";
echo "\"last contact\" column: the inbox importer backfilled on 6-7 November, so every\n";
echo "note carries that date whatever day the customer actually wrote. Treat the whole\n";
echo "list as \"no reply since early November at the latest\".\n\n";

$deep = array_values(array_filter($L, fn($r)=>$r['notes'] >= 13));
echo "## A. The ten deepest conversations (13-30 emails each)\n\n";
echo "These people spent hours on you. Nobody exchanges 25 emails about fabric weight\n";
echo "unless they intend to buy.\n\n";
echo "| id | who | email | enquired | signals |\n|---|---|---|---|---|\n";
foreach ($deep as $r) echo $line($r)."\n";

echo "\n## B. Said the price was too high\n\n";
echo "A stated objection is the easiest thing on this list to answer. One of these\n";
echo "wrote that a \$130-210 per-piece sample was too much to authorise.\n\n";
echo "| id | who | email | enquired | signals |\n|---|---|---|---|---|\n";
foreach ($L as $r) if ($r['price'] && $r['notes'] < 13) echo $line($r)."\n";

echo "\n## C. Named a date\n\n";
echo "Check each one: a passed deadline needs a different opening to a future one.\n\n";
echo "| id | who | email | enquired | signals |\n|---|---|---|---|---|\n";
foreach ($L as $r) if ($r['deadline'] && !$r['price'] && $r['notes'] < 13) echo $line($r)."\n";

echo "\n## D. Sent artwork or a tech pack\n\n";
echo "Somebody who sends a tech pack has already done the expensive part.\n\n";
echo "| id | who | email | enquired | signals |\n|---|---|---|---|---|\n";
foreach ($L as $r) if ($r['files'] && !$r['price'] && !$r['deadline'] && $r['notes'] < 13) echo $line($r)."\n";

$done = [];
foreach ($L as $r) if ($r['notes']>=13 || $r['price'] || $r['deadline'] || $r['files']) $done[$r['id']]=1;
echo "\n## E. The rest\n\n";
echo "| id | who | email | enquired | signals |\n|---|---|---|---|---|\n";
foreach ($L as $r) if (!isset($done[$r['id']])) echo $line($r)."\n";

echo "\n\n---\n\n# What each of the top 12 actually asked for\n\n";
foreach (array_slice($L,0,12) as $n=>$r) {
  printf("### %d. #%s %s - %s emails\n", $n+1, $r['id'], ($r['company'] ?: $r['name']) ?: '(no name)', $r['notes']);
  printf("%s &lt;%s&gt; %s - enquired %s via %s\n\n", $r['name'], $r['email'], $r['country'],
         substr($r['created_at'],0,10), $r['form_type']);
  printf("> %s\n\n", substr($r['msg'],0,520) ?: '(no message stored)');
}
