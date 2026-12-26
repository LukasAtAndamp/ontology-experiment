# Himalayan Database: documentation as found

Assembled unchanged from the public TidyTuesday readmes (2025-01-21 for peaks and expeditions, 2020-09-22 for members). The members dictionary there uses renamed columns; the raw column each comes from is in the code below it.

### Data Dictionary

# `exped_tidy.csv`

|variable          |class         |description                           |
|:-----------------|:-------------|:-------------------------------------|
|EXPID             |factor |Expedition ID. |
|PEAKID            |factor |Peak ID |
|YEAR              |factor |Year of the expedition. |
|SEASON            |integer       |Season of the expedition as an integer. |
|SEASON_FACTOR     |character     | Season of the expedition converted to a the descriptive name. |
|HOST              |integer       |Host county of the expedition as an integer. |
|HOST_FACTOR       |character     |Host country of the expedition converted to a descriptive name. |
|ROUTE1            |factor |Climbing route 1. |
|ROUTE2            |factor |Climbing route 2. |
|ROUTE3            |factor |Climbing route 3. |
|ROUTE4            |factor |Climbing route 4. |
|NATION            |factor |Principle nationality. |
|LEADERS           |factor |Leadership of the expedition. |
|SPONSOR           |factor |Expedition sponsor / name. |
|SUCCESS1          |logical       |Success on route 1? |
|SUCCESS2          |logical       |Success on route 2? |
|SUCCESS3          |logical       |Success on route 3? |
|SUCCESS4          |logical       |Success on route 4? |
|ASCENT1           |factor |Ascent numbers for route 1. |
|ASCENT2           |factor |Ascent numbers for route 2. |
|ASCENT3           |factor |Ascent numbers for route 3. |
|ASCENT4           |factor |Ascent numbers for route 4. |
|CLAIMED           |logical       |Success claimed? |
|DISPUTED          |logical       |Success disputed? |
|COUNTRIES         |factor |Other countries. |
|APPROACH          |factor |Approach march. |
|BCDATE            |date          |Date arrived at base camp. |
|SMTDATE           |date          |Date reached summit. |
|SMTTIME           |factor |Time reached summit. |
|SMTDAYS           |integer       |Number of days to summit / high-point. |
|TOTDAYS           |integer       |Total number of days. |
|TERMDATE          |date          |Date the expedition was terminated. |
|TERMREASON        |integer       |Reason the expedition was terminated as an integer. |
|TERMREASON_FACTOR |character     |Reason the expedition was terminated converted to a descriptive name. |
|TERMNOTE          |factor |Termination details. |
|HIGHPOINT         |integer       |Expedition high-point. |
|TRAVERSE          |logical       |Did the expedition traverse. |
|SKI               |logical       |Ski / snowboard descent? |
|PARAPENTE         |logical       |Parapente descent? |
|CAMPS             |integer       |Number of high camps above base camp. |
|ROPE              |integer       |Amount of fixed rope. |
|TOTMEMBERS        |integer       |Number of members. |
|SMTMEMBERS        |integer       |Number of members on summit. |
|MDEATHS           |integer       |Number of member deaths. |
|TOTHIRED          |integer       |Number of hired personnel (above base camp). |
|SMTHIRED          |integer       |Number of hired personnel on summit. |
|HDEATHS           |integer       |Number of hired personnel deaths. |
|NOHIRED           |logical       |No hired personnel used above base camp. |
|O2USED            |logical       |Oxygen used? |
|O2NONE            |logical       |Oxygen not used? |
|O2CLIMB           |logical       |Oxygen climbing? |
|O2DESCENT         |logical       |Oxygen descending? |
|O2SLEEP           |logical       |Oxygen sleeping? |
|O2MEDICAL         |logical       |Oxygen used medically? |
|O2TAKEN           |logical       |Oxygen taken, not used? |
|O2UNKWN           |logical       |Oxygen use unknown? |
|OTHERSMTS         |factor |Other summits. |
|CAMPSITES         |factor |Campsite details. |
|ROUTEMEMO         |factor |Route details. |
|ACCIDENTS         |factor |Accidents on the expedition. |
|ACHIEVMENT        |factor |Achievements. |
|AGENCY            |factor |Trekking agency. |
|COMRTE            |logical       |Commercial route? |
|STDRTE            |logical       |8000m standard route? |
|PRIMRTE           |logical       |Route info with primary expedition? |
|PRIMMEM           |logical       |Member info with primary expedition? |
|PRIMREF           |logical       |Literature info with primary expedition? |
|PRIMID            |factor |Primary expedition ID (if any). |
|CHKSUM            |integer       |Internal consistency check. |

# `peaks_tidy.csv`

|variable       |class     |description                           |
|:--------------|:---------|:-------------------------------------|
|PEAKID     |integer |Peak ID, the key field (unique identifier) for each record. |
|PKNAME     |integer |Peak name. |
|PKNAME2    |integer |Peak name 2. |
|LOCATION   |integer |Location of the peak. |
|HEIGHTM    |integer |Peak height in meters. |
|HEIGHTF    |integer |Peak height in feet. |
|HIMAL      |integer |Mountain range identifier.  See HIMAL_FACTOR for names.  |
|HIMAL_FACTOR   |integer   |Mountain range name. |
|REGION   |integer   |Region identifier. |
|REGION_FACTOR  |character |Region name. |
|OPEN     |logical   |Indicates  whether the peak is open for expeditions. |
|UNLISTED       |logical   |Indicates whether the peak is unlisted in official records. |
|TREKKING       |logical   |Indicates whether the peak is a trekking peak. |
|TREKYEAR        |integer   |Year the peak was designated as a trekking peak. |
|RESTRICT        |logical   |Indicates whether the peak is restricted for climbing or access. |
|PHOST           |integer   |Primary host country identifier for the peak. See PHOST_FACTOR for names. |
|PHOST_FACTOR    |character |Primary host country name corresponding to the PHOST identifier. |
|PSTATUS         |integer   |Climbing status identifier for the peak. See PSTATUS_FACTOR for names. |
|PSTATUS_FACTOR  |character |Climbing status description corresponding to the PSTATUS identifier. |
|PEAKMEMO        |character |Additional notes or remarks about the peak. |
|PYEAR           |integer   |Year of the first recorded climbing attempt on the peak. |
|PSEASON         |character |Climbing season associated with the first recorded ascent or expedition. |
|PEXPID          |integer   |Expedition ID associated with the first recorded climb. |
|PSMTDATE        |character |Date of the first successful summit. |
|PCOUNTRY        |character |Country of origin for the expedition or climbers. |
|PSUMMITERS      |integer   |Number of climbers who first reached the summit. |
|PSMTNOTE        |character |Notes or remarks related to the first successful summit. |
|REFERMEMO       |character |Peak chronology references. |
|PHOTOMEMO       |character |Peak photo references. |

### Recoding of integer codes (from the cleaning script)

```r
peaks_tidy <- peaks_temp |> 
  dplyr::mutate(HIMAL_FACTOR = case_when(
    HIMAL == 0  ~ "Unclassified",
    HIMAL == 1  ~ "Annapurna",
    HIMAL == 2  ~ "Api/Byas Risi/Guras",
    HIMAL == 3  ~ "Damodar",
    HIMAL == 4  ~ "Dhaulagiri",
    HIMAL == 5  ~ "Ganesh/Shringi",
    HIMAL == 6  ~ "Janak/Ohmi Kangri",
    HIMAL == 7  ~ "Jongsang",
    HIMAL == 8  ~ "Jugal",
    HIMAL == 9  ~ "Kangchenjunga/Simhalila",
    HIMAL == 10 ~ "Kanjiroba",
    HIMAL == 11 ~ "Kanti/Palchung",
    HIMAL == 12 ~ "Khumbu",
    HIMAL == 13 ~ "Langtang",
    HIMAL == 14 ~ "Makalu",
    HIMAL == 15 ~ "Manaslu/Mansiri",
    HIMAL == 16 ~ "Mukut/Mustang",
    HIMAL == 17 ~ "Nalakankar/Chandi/Changla",
    HIMAL == 18 ~ "Peri",
    HIMAL == 19 ~ "Rolwaling",
    HIMAL == 20 ~ "Saipal",
    TRUE ~ "Unknown" # Default case if a value doesn't match
  ),
  .after = HIMAL
  ) |> 
  mutate(REGION_FACTOR = case_when(
    REGION == 0 ~ "Unclassified",
    REGION == 1 ~ "Kangchenjunga-Janak",
    REGION == 2 ~ "Khumbu-Rolwaling-Makalu",
    REGION == 3 ~ "Langtang-Jugal",
    REGION == 4 ~ "Manaslu-Ganesh",
    REGION == 5 ~ "Annapurna-Damodar-Peri",
    REGION == 6 ~ "Dhaulagiri-Mukut",
    REGION == 7 ~ "Kanjiroba-Far West",
    TRUE        ~ "Unknown" # Default case if a value doesn't match
  ),
  .after = REGION
  ) |> 
  mutate(PHOST_FACTOR = case_when(
    PHOST == 0 ~ "Unclassified",
    PHOST == 1 ~ "Nepal only",
    PHOST == 2 ~ "China only",
    PHOST == 3 ~ "India only",
    PHOST == 4 ~ "Nepal & China",
    PHOST == 5 ~ "Nepal & India",
    PHOST == 6 ~ "Nepal, China & India",
    TRUE       ~ "Unknown" # Default case if a value doesn't match
  ),
  .after = PHOST
  ) |> 
  mutate(PSTATUS_FACTOR = case_when(
    PSTATUS == 0 ~ "Unknown",
    PSTATUS == 1 ~ "Unclimbed",
    PSTATUS == 2 ~ "Climbed",
    TRUE         ~ "Invalid" # Default case if a value doesn't match
  ),
  .after = PSTATUS
  ) |> 
  mutate(across(c(HIMAL_FACTOR, PHOST_FACTOR, PSTATUS_FACTOR), ~ factor(.)))

###_____________________________________________________________________________
### Add columns that recode some variables that are integers into character
### strings that describe their subject in the expeditions dataset
###_____________________________________________________________________________

exped_tidy <- exped_temp |> 
  dplyr::mutate(SEASON_FACTOR = case_when(SEASON == 0 ~ "Unknown",
                                          SEASON == 1 ~ "Spring",
                                          SEASON == 2 ~ "Summer",
                                          SEASON == 3 ~ "Autumn",
                                          SEASON == 4 ~ "Winter",
                                          TRUE ~ NA_character_
                                          ),
                .after = SEASON
                ) |> 
  dplyr::mutate(HOST_FACTOR = case_when(HOST == 0 ~ "Unknown",
                                        HOST == 1 ~ "Nepal",
                                        HOST == 2 ~ "China",
                                        HOST == 3 ~ "India",
                                        TRUE ~ NA_character_
                                        ),
                .after = HOST
                ) |> 
  dplyr::mutate(TERMREASON_FACTOR = case_when(TERMREASON == 0 ~ "Unknown",
                                       TERMREASON == 1 ~ "Success (main peak)",
                                       TERMREASON == 2 ~ "Success (subpeak, foresummit)",
                                       TERMREASON == 3 ~ "Success (claimed)",
                                       TERMREASON == 4 ~ "Bad weather (storms, high winds)",
                                       TERMREASON == 5 ~ "Bad conditions (deep snow, avalanching, falling ice, or rock)",
                                       TERMREASON == 6 ~ "Accident (death or serious injury)",
                                       TERMREASON == 7 ~ "Illness, AMS, exhaustion, or frostbite",
                                       TERMREASON == 8 ~ "Lack (or loss) of supplies, support or equipment",
                                       TERMREASON == 9 ~ "Lack of time",
                                       TERMREASON == 10 ~ "Route technically too difficult, lack of experience, strength, or motivation",
                                       TERMREASON == 11 ~ "Did not reach base camp",
                                       TERMREASON == 12 ~ "Did not attempt climb",
                                       TERMREASON == 13 ~ "Attempt rumored",
                                       TERMREASON == 14 ~ "Other"
                                       ),
                .after = TERMREASON
                ) |> 
  filter(grepl(pattern = "202[01234]", x = YEAR))

################################################################################
### End  #######################################################################
################################################################################
```

### `members.csv`

| variable             | class     | description                                                  |
| :------------------- | :-------- | :----------------------------------------------------------- |
| expedition_id        | character | Unique identifier for expedition. Can be linked to `peaks` or `members` tables. |
| member_id            | character | Unique identifier for the person. This is *not* consistent across expeditions, so you cannot use a single `member_id` to look up all expeditions a person was part of. |
| peak_id              | character | Unique identifier for peak. Can be linked to `peaks` table.  |
| peak_name            | character | Common name for peak                                         |
| year                 | double    | Year of expedition                                           |
| season               | character | Season of expedition (Spring, Summer, etc.)                  |
| sex                  | character | Sex of the person                                            |
| age                  | double    | Age of the person. Depending on the best available data, this could be as of the summit date, the date of death, or the date of arrival at basecamp. |
| citizenship          | character | Citizenship of the person                                    |
| expedition_role      | character | Role of the person on the expedition                         |
| hired                | logical   | Whether the person was hired by the expedition               |
| highpoint_metres     | double    | Elevation highpoint of the person                            |
| success              | logical   | Whether the person was successful in summitting a main peak or sub-peak, depending on the goal of expedition |
| solo                 | logical   | Whether the person attempted a solo ascent                   |
| oxygen_used          | logical   | Whether the person used oxygen                               |
| died                 | logical   | Whether the person died                                      |
| death_cause          | character | Primary cause of death                                       |
| death_height_metres  | double    | Height at which the person died                              |
| injured              | logical   | Whether the person was injured                               |
| injury_type          | character | Primary cause of injury                                      |
| injury_height_metres | double    | Height at which the injury occurred                          |



```r
  read_csv("./himalayan-expeditions/raw/members.csv", guess_max = 100000) %>%
  left_join(peak_names, by = c("PEAKID" = "peak_id")) %>%
  transmute(
    expedition_id = EXPID,
    member_id = paste(EXPID, MEMBID, sep = "-"),
    peak_id = PEAKID,
    peak_name,
    year = MYEAR,
    season = MSEASON,
    sex = SEX,
    age = CALCAGE,
    citizenship = CITIZEN,
    expedition_role = STATUS,
    hired = HIRED,
    # Highpoint of 0 is most likely missing value
    highpoint_metres = ifelse(MPERHIGHPT == 0, NA, MPERHIGHPT),
    success = MSUCCESS,
    solo = MSOLO,
    oxygen_used = MO2USED,
    died = DEATH,
    death_cause = DEATHTYPE,
    # Height of 0 is most likely missing value
    death_height_metres = ifelse(DEATHHGTM == 0, NA, DEATHHGTM),
    injured = INJURY,
    injury_type = INJURYTYPE,
    # Height of 0 is most likely missing value
    injury_height_metres = ifelse(INJURYHGTM == 0, NA, INJURYHGTM)
  ) %>%
  mutate(
    season = case_when(
      season == 0 ~ "Unknown",
      season == 1 ~ "Spring",
      season == 2 ~ "Summer",
      season == 3 ~ "Autumn",
      season == 4 ~ "Winter"
    ),
    age = ifelse(age == 0, NA, age),
    death_cause = case_when(
      death_cause == 0 ~ "Unspecified",
      death_cause == 1 ~ "AMS",
      death_cause == 2 ~ "Exhaustion",
      death_cause == 3 ~ "Exposure / frostbite",
      death_cause == 4 ~ "Fall",
      death_cause == 5 ~ "Crevasse",
      death_cause == 6 ~ "Icefall collapse",
      death_cause == 7 ~ "Avalanche",
      death_cause == 8 ~ "Falling rock / ice",
      death_cause == 9 ~ "Disappearance (unexplained)",
      death_cause == 10 ~ "Illness (non-AMS)",
      death_cause == 11 ~ "Other",
      death_cause == 12 ~ "Unknown"
    ),
    injury_type = case_when(
      injury_type == 0 ~ "Unspecified",
      injury_type == 1 ~ "AMS",
      injury_type == 2 ~ "Exhaustion",
      injury_type == 3 ~ "Exposure / frostbite",
      injury_type == 4 ~ "Fall",
      injury_type == 5 ~ "Crevasse",
      injury_type == 6 ~ "Icefall collapse",
      injury_type == 7 ~ "Avalanche",
      injury_type == 8 ~ "Falling rock / ice",
      injury_type == 9 ~ "Disappearance (unexplained)",
      injury_type == 10 ~ "Illness (non-AMS)",
      injury_type == 11 ~ "Other",
      injury_type == 12 ~ "Unknown"
    ),
    death_cause = ifelse(died, death_cause, NA_character_),
    death_height_metres = ifelse(died, death_height_metres, NA),
    injury_type = ifelse(injured, injury_type, NA_character_),
    injury_height_metres = ifelse(injured, injury_height_metres, NA)
  )

```
