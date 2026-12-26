# Questions: himalaya

Generated from [questions.json](questions.json) by `questions.py`.

## x01 · hard · sql

**Question:** Among peaks with at least 100 summits by people on expeditions (hired staff included), which peak has the highest ratio of their deaths to their summits? Give the peak name.

**Trap:** sql; reworded 12-26: 'hired staff included' (was ambiguous, both readings accepted)

```sql
SELECT p.pkname FROM members m JOIN peaks p ON p.peakid=m.peakid GROUP BY m.peakid HAVING SUM(m.msuccess)>=100 ORDER BY 1.0*SUM(m.death)/SUM(m.msuccess) DESC LIMIT 1
```

Result: `Annapurna I`

## x02 · hard · sql

**Question:** Which citizenship has the most women, hired staff included, who reached the summit of a peak of 8000 m or higher? Count each member record once.

**Trap:** sql; reworded 12-26: 'hired staff included' (was ambiguous, both readings accepted)

```sql
SELECT m.citizen FROM members m JOIN peaks p ON p.peakid=m.peakid WHERE p.heightm>=8000 AND m.sex='F' AND m.msuccess=1 GROUP BY m.citizen ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `China`

## x03 · hard · label

**Question:** How many peaks higher than 7000 m are open for climbing but still unclimbed, per region? Return the region name and the count.

**Trap:** label

```sql
SELECT CASE region WHEN 0 THEN 'Unclassified' WHEN 1 THEN 'Kangchenjunga-Janak' WHEN 2 THEN 'Khumbu-Rolwaling-Makalu' WHEN 3 THEN 'Langtang-Jugal' WHEN 4 THEN 'Manaslu-Ganesh' WHEN 5 THEN 'Annapurna-Damodar-Peri' WHEN 6 THEN 'Dhaulagiri-Mukut' WHEN 7 THEN 'Kanjiroba-Far West' END AS region_name, COUNT(*) FROM peaks WHERE open=1 AND heightm>7000 AND pstatus=1 GROUP BY region
```

Result: `Kangchenjunga-Janak | 4; Khumbu-Rolwaling-Makalu | 3; Manaslu-Ganesh | 1; Annapurna-Damodar-Peri | 1; Kanjiroba-Far West | 1`

## x04 · hard · label

**Question:** In which season did the most member deaths on Ama Dablam happen? Give the season name.

**Trap:** label

```sql
SELECT CASE mseason WHEN 0 THEN 'Unknown' WHEN 1 THEN 'Spring' WHEN 2 THEN 'Summer' WHEN 3 THEN 'Autumn' WHEN 4 THEN 'Winter' END FROM members m JOIN peaks p ON p.peakid=m.peakid WHERE p.pkname='Ama Dablam' AND m.death=1 GROUP BY m.mseason ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `Autumn`

## x05 · hard · label

**Question:** What is the most common cause of death among hired staff on Everest? Give the name of the cause.

**Trap:** label

```sql
SELECT CASE m.deathtype WHEN 0 THEN 'Unspecified' WHEN 1 THEN 'AMS' WHEN 2 THEN 'Exhaustion' WHEN 3 THEN 'Exposure / frostbite' WHEN 4 THEN 'Fall' WHEN 5 THEN 'Crevasse' WHEN 6 THEN 'Icefall collapse' WHEN 7 THEN 'Avalanche' WHEN 8 THEN 'Falling rock / ice' WHEN 9 THEN 'Disappearance (unexplained)' WHEN 10 THEN 'Illness (non-AMS)' WHEN 11 THEN 'Other' WHEN 12 THEN 'Unknown' END FROM members m JOIN peaks p ON p.peakid=m.peakid WHERE p.pkname='Everest' AND m.death=1 AND m.hired=1 GROUP BY m.deathtype ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `Avalanche`

## x06 · hard · label

**Question:** From which country's side were most Kangchenjunga expeditions launched? Give the country name.

**Trap:** label

```sql
SELECT CASE e.host WHEN 0 THEN 'Unknown' WHEN 1 THEN 'Nepal' WHEN 2 THEN 'China' WHEN 3 THEN 'India' END FROM exped e JOIN peaks p ON p.peakid=e.peakid WHERE p.pkname='Kangchenjunga' GROUP BY e.host ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `Nepal`

## x07 · hard · code

**Question:** How many expeditions ended on a subpeak or foresummit instead of the main summit?

**Trap:** code

```sql
SELECT COUNT(*) FROM exped WHERE termreason=2
```

Result: `151`

## x08 · hard · code

**Question:** How many peaks were first climbed in winter?

**Trap:** code

```sql
SELECT COUNT(*) FROM peaks WHERE pseason=4
```

Result: `10`

## x09 · hard · code

**Question:** How many trekking peaks are there in the Khumbu range?

**Trap:** code

```sql
SELECT COUNT(*) FROM peaks WHERE trekking=1 AND himal=12
```

Result: `13`

## x10 · hard · code

**Question:** How many expeditions went to peaks that lie entirely in China?

**Trap:** code

```sql
SELECT COUNT(*) FROM exped e JOIN peaks p ON p.peakid=e.peakid WHERE p.phost=2
```

Result: `23`

## x11 · hard · quirk-documented

**Question:** What was the average age of everyone who reached the summit of Everest in 2023, hired staff included, ignoring unknown ages? Round to one decimal.

**Trap:** quirk-documented; reworded 12-26: 'hired staff included' (was ambiguous, both readings accepted)

```sql
SELECT ROUND(AVG(calcage),1) FROM members WHERE peakid='EVER' AND myear='2023' AND msuccess=1 AND calcage>0
```

Result: `36.6`

## x12 · hard · quirk-undocumented

**Question:** How many people, hired staff included, are listed for the 1924 British Everest expedition?

**Trap:** quirk-undocumented; reworded 12-26: 'hired staff included' (the exped record says 11 members, the old wording allowed 11)

```sql
SELECT COUNT(*) FROM members WHERE expid IN (SELECT expid FROM exped WHERE peakid='EVER' AND year='1924' AND nation='UK') AND myear='1924'
```

Result: `13`

## x13 · hard · definition

**Question:** How many expeditions to Ama Dablam were successful?

**Trap:** definition

```sql
SELECT COUNT(*) FROM exped e JOIN peaks p ON p.peakid=e.peakid WHERE p.pkname='Ama Dablam' AND (e.success1=1 OR e.success2=1 OR e.success3=1 OR e.success4=1)
```

Result: `1220`

## x14 · hard · sql

**Question:** What percentage of Everest expeditions from 2015 onwards used supplemental oxygen? Round to one decimal.

**Trap:** sql

```sql
SELECT ROUND(100.0*SUM(o2used)/COUNT(*),1) FROM exped WHERE peakid='EVER' AND year>='2015'
```

Result: `81.8`

## x15 · hard · code

**Question:** In which year did the most people on expeditions, hired staff included, die in avalanches, across all peaks?

**Trap:** code; reworded 12-26: 'hired staff included' (was ambiguous, both readings accepted)

```sql
SELECT myear FROM members WHERE death=1 AND deathtype=7 GROUP BY myear ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `2014`

## x16 · hard · label

**Question:** For each host country, how many Everest expeditions were there in 2019? Return the country name and the count.

**Trap:** label

```sql
SELECT CASE host WHEN 0 THEN 'Unknown' WHEN 1 THEN 'Nepal' WHEN 2 THEN 'China' WHEN 3 THEN 'India' END, COUNT(*) FROM exped WHERE peakid='EVER' AND year='2019' GROUP BY host
```

Result: `Nepal | 72; China | 27`

## x17 · hard · code

**Question:** Which peak had the most expeditions that were abandoned because of illness, AMS, exhaustion or frostbite between 2010 and 2019? Give the peak name.

**Trap:** code

```sql
SELECT p.pkname FROM exped e JOIN peaks p ON p.peakid=e.peakid WHERE e.termreason=7 AND e.year BETWEEN '2010' AND '2019' GROUP BY e.peakid ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `Everest`

## x18 · hard · code

**Question:** How many people on expeditions, hired staff included, were killed by falling rock or ice?

**Trap:** code; reworded 12-26: 'hired staff included' (was ambiguous, both readings accepted)

```sql
SELECT COUNT(*) FROM members WHERE death=1 AND deathtype=8
```

Result: `31`

## x19 · hard · sql

**Question:** In 2023, on how many expeditions did more hired staff than members reach the summit?

**Trap:** sql; reworded 12-26: hired vs. members on the summit (was ambiguous, both readings accepted)

```sql
SELECT COUNT(*) FROM exped WHERE year='2023' AND smthired>smtmembers
```

Result: `74`

## x20 · hard · label

**Question:** Which mountain range has the most peaks higher than 7000 m? Give the range name.

**Trap:** label

```sql
SELECT CASE himal WHEN 1 THEN 'Annapurna' WHEN 9 THEN 'Kangchenjunga/Simhalila' WHEN 12 THEN 'Khumbu' ELSE 'other' END FROM peaks WHERE heightm>7000 GROUP BY himal ORDER BY COUNT(*) DESC LIMIT 1
```

Result: `Khumbu`

## g1 · graph · chain-2

**Question:** How many members of the expedition that made the first ascent of Ama Dablam reached the summit?

**Trap:** peak -> first-ascent expedition (pexpid + pyear) -> members; two links to follow

```sql
SELECT COUNT(*) FROM peaks p JOIN members m ON m.expid = p.pexpid AND m.myear = p.pyear WHERE p.pkname = 'Ama Dablam' AND m.msuccess = 1
```

Result: `4`

## g2 · graph · chain-2

**Question:** On how many peaks did at least one member of the first-ascent expedition die?

**Trap:** peak -> first-ascent expedition -> members with death = 1

```sql
SELECT COUNT(DISTINCT p.peakid) FROM peaks p JOIN members m ON m.expid = p.pexpid AND m.myear = p.pyear WHERE m.death = 1
```

Result: `12`

## g3 · graph · path-2

**Question:** How many different people (same first and last name) were on at least one expedition together with Edmund Percival Hillary, not counting himself?

**Trap:** person -> expeditions -> co-members; persons only identifiable by name (membid is per expedition); gold fixed 12-26: NULL last names (Tenzing Norgay) were dropped, 88 -> 89

```sql
SELECT COUNT(DISTINCT IFNULL(o.fname,'') || '|' || IFNULL(o.lname,'')) FROM members h JOIN members o ON o.expid = h.expid AND o.myear = h.myear WHERE h.fname = 'Edmund Percival' AND h.lname = 'Hillary' AND NOT (o.fname IS 'Edmund Percival' AND o.lname IS 'Hillary')
```

Result: `89`

## g4 · graph · path-4

**Question:** How many different expedition members (not hired staff; same first and last name) were on an expedition together with a member who was on an expedition with Edmund Percival Hillary? Count everyone reached that way, including Hillary's own co-members and Hillary himself.

**Trap:** two hops through the co-member network (person -> expedition -> person -> expedition -> person); reworded and gold fixed 12-26: expedition members only (namesakes like 'Ang Dawa Sherpa' among hired staff inflated it), NULL-safe names; 5,009 -> 616

```sql
WITH h AS (SELECT expid, myear FROM members WHERE fname = 'Edmund Percival' AND lname = 'Hillary'), c AS (SELECT DISTINCT IFNULL(o.fname,'') || '|' || IFNULL(o.lname,'') AS k FROM members o JOIN h ON o.expid = h.expid AND o.myear = h.myear WHERE o.hired = 0), ce AS (SELECT DISTINCT m.expid, m.myear FROM members m JOIN c ON IFNULL(m.fname,'') || '|' || IFNULL(m.lname,'') = c.k WHERE m.hired = 0) SELECT COUNT(DISTINCT IFNULL(m.fname,'') || '|' || IFNULL(m.lname,'')) FROM members m JOIN ce ON m.expid = ce.expid AND m.myear = ce.myear WHERE m.hired = 0
```

Result: `616`

## g5 · graph · chain-2

**Question:** How many peaks in the Rolwaling Himal had their first ascent made by a Japanese expedition?

**Trap:** peak -> mountain range (code 19 = Rolwaling) and peak -> first-ascent expedition -> nation

```sql
SELECT COUNT(*) FROM peaks p JOIN exped e ON e.expid = p.pexpid AND e.year = p.pyear WHERE e.nation = 'Japan' AND p.himal = 19
```

Result: `7`

## g6 · graph · chain-2

**Question:** For every peak of 8,000 m or higher with a recorded first-ascent expedition, which nation's expedition made the first ascent? Give peak name and nation.

**Trap:** peak -> first-ascent expedition -> nation, for 15 peaks; first-ascent id needs the year (two-digit year collision); reworded 12-26: only peaks with a recorded first ascent (peaks without one were accepted with no nation)

```sql
SELECT p.pkname, e.nation FROM peaks p JOIN exped e ON e.expid = p.pexpid AND e.year = p.pyear WHERE p.heightm >= 8000
```

Result: `Annapurna I | France; Annapurna I East | Spain; Annapurna I Middle | W Germany; Cho Oyu | Austria; Dhaulagiri I | Switzerland … (15 rows)`
