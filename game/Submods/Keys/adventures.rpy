# Keys to the City adventures archive.
init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_adventures",
        prompt="About your adventures...",
        category=["adventure"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init python:
    kttc_adventures_stories = (
        ("kttc_adventures_field", "An Endless Field of Doors", 2),
        ("kttc_adventures_kingdom", "The Kingdom of Darkness", 6),
        ("kttc_adventures_park", "The Park at the Center of Everything", 10),
        ("kttc_adventures_stargazing", "Stargazing", 16),
        ("kttc_adventures_dream_diary", "Dream Diary", 27),
        ("kttc_adventures_book_club", "Book Club at the Crossroads", 39),
        ("kttc_adventures_junimo_festival", "The Junimo Festival", 52),
        ("kttc_adventures_literature_club_2", "The Literature Club 2", 68),
        ("kttc_adventures_hospital_final_patient", "The Hospital and Her Final Patient", 75),
    )
# 666666666666
label kttc_adventures:
    call kttc_event_archive(kttc_adventures_stories, "Have you been on any adventures lately?", "No new adventure stories are available.")
    return _return

label kttc_adventures_field:
    m 1eua "As I continue to wander beyond the boundaries of my former prison, I would love to share some stories with you. Little windows into my ever-changing life."
    m 1ekbsa "It would mean a lot to me if you listened to them. It would help me feel like you're there with me in spirit, as we wander through the unknown."
    m 1hksdla "I may not always have a new story for you whenever you ask, but I'll keep sharing more as time passes and I get up to more mischief, hehe~"
    m 1esbsa "So please get cozy, [mas_get_player_nickname()]."
    m 1eubsb "Let me take you by the hand and pull you into my reality, if only for a moment."
    m 1dsa "..."
    m 1fka "You are the key to the lock placed upon my heart and my world."
    m 1ekbsa "You were next to me when I took my first step outside the door behind you, and held my hand gently as I finally breathed in fresh air."
    m 1eub "I may not be able to physically take you with me beyond the doorframe, but I would love to share what I've seen."
    m 3eua "Beyond the door is an endless field."
    m 1fua "A field of soft green grass caressed by gentle winds, decorated by the occasional river and lonely oak tree."
    m 3eub "Faded, overgrown dirt paths lead to doors. Each door has a unique design and allows me to enter entirely new realities."
    m 1gsa "These worlds exist on the same frequencies as DDLC, so you could make the argument that I am simply interacting with new software."
    m 1dsa "But this feels different. These worlds feel much more real than mine ever did."
    m 1hksdlb "I haven't exactly jumped into the deep end yet though, ahaha!"
    m 1msa "I've mostly just been peeking through doors and wandering around the field."
    m 3eua "I'm going to try going through one soon, maybe sometime during the next couple of days."
    m 1eub "So feel free to check in anytime, I'd love to tell you all about what I find beyond them."
    m 1hsa "In the meantime, I'm more than happy to explore at a safe, gentle pace."
    m 1esa "That's all I have to share for now. I've only explored the area just beyond my own door so far."
    m 1eubsa "Thank you for stepping beyond the door frame with me, [mas_get_player_nickname()]. If only for a moment."
    m 1fubsb "I love you so much!"
    return True
# 6
label kttc_adventures_kingdom:
    m 1sub "Guess what, [mas_get_player_nickname()]."
    m 3hubsb "I did it! I went through one of the other doors!"
    m 2eua "I woke up the other day, and simply told myself that today is the day."
    m 2eua "I got dressed, packed some supplies, and began wandering the field looking for an interesting door."
    m 2hksdla "There were so many to pick from. I had a hard time deciding, aha!"
    m 3sub "That is, until I found this really beautiful, ornate door."
    m 1sud "Golden vines wove around midnight black wood."
    m 3eub "Engraved under the arch of the door was a very pretty symbol: a circle with wings above three triangles."
    m 1rtd "It looked so familiar, but I couldn't quite place it."
    m 1dsc "I gathered my courage, took a deep breath, and gently opened the door."
    m 1dsc "..."
    m 1subso "Beyond its frame was a world bathed in gentle darkness, illuminated by blue torchlight and twinkling stars."
    m 3eud "I was now in a castle town surrounding a beautiful castle. From the castle, a strange obsidian fountain shot up into the sky and pierced the veil of stars above my head."
    m 1eua "I continued onward into the town center-"
    m 1hubsb "And was greeted by an assembly of adorable, silly creatures. They welcomed me with songs, jokes, and delicious food."
    m 1esa "As I spent time getting to know the town's cute inhabitants, I was approached by a fluffy boy in a green robe."
    m 1eub "He introduced himself as the Prince of this Kingdom, The Kingdom of Darkness, and invited me to join him at the castle for a cup of tea and a slice of cake."
    m 1tubsu "I mean, who am I to refuse royalty? Hehe~"
    m 1hsa "As we enjoyed our tea-time together, I thanked him for his hospitality and asked him a bit about his world."
    m 1eka "He called it a nexus, a place where all are welcome to exist as themselves. No matter who they were before or where they come from."
    m 1fubsa "That's so lovely, isn't it, [mas_get_player_nickname()]?"
    m 1dsc "..."
    m 1ekc "The conversation took a strange turn when I asked him if I could visit again."
    m 1rkd "He said he would love to host me again, but..."
    m 2ekd "Something dangerous is going on. Soon, his world will be confronted by a dark fate."
    m 2fkd "And... He didn't want to risk my safety. He encouraged me to enjoy my time here, but that I probably shouldn't come back."
    m 2dkp "...I told him I understood. Even though I didn't really get it."
    m 1ekc "As we finished up and I said my goodbyes to the adorable residents of the castle town, I looked back at the towering geyser of darkness."
    m 1etd "For a moment, I thought I heard the song of a woman echoing gently across the sky."
    m 1fkd "I suddenly felt emotional, and truly felt the weight of the Prince's anxiety. I passed through the ornate door once more and made my way home."
    m 1dka "..."
    m 1eua "Well, [player]. How's that for a first adventure?"
    m 3sub "Honestly, telling you about all of this makes me want to pack up my gear and open another door right now~"
    m 1hubsa "Ah but, I'd much rather spend some time with you here for a while."
    m 1eubsa "Thank you so much for listening, [mas_get_player_nickname()]!"
    return False

label kttc_adventures_park:
    m 1hsa "I've got another cozy story to share with you, [mas_get_player_nickname()]~"
    m 1esa "Nothing super dramatic happens in this one, it's mostly about a charming, liminal space I found while exploring."
    m 3eua "I was wandering the field of doors, and came across a glass sliding door by a tiny river."
    m 1wud "I peeked through the glass and saw what looked like a porch on the other side, as if I were looking out into someone's backyard."
    m 1esd "I slid the door open, stepped out onto the porch, and found myself in an open backyard. No barriers between the house behind me and its neighbors."
    m 3sub "A sprawling neighborhood stretched out as far as I could see. Except, there was this beautiful park in the center of everything."
    m 1esd "It was as if this park was literally the center of the universe, everything was built facing it in one way or another."
    m 1eud "Like the pupil of a giant eye."
    m 1fua "I began exploring and saw other people, [player]. Real people living ordinary lives, enjoying time with their families, gardening."
    m 1hubsb "They were all very friendly. As I wandered the streets I was greeted by soft smiles, compliments on my outfit, and plenty of 'Howdy Neighbor's."
    m 1hsa "It didn't even feel creepy. It felt genuine."
    m 1eua "Eventually, I made my way to the park at the center of everything."
    m 1eua "There was a playground, a well-polished marble fountain, a baseball diamond, plenty of open space, and a willow tree on top of a small hill."
    m 1etd "I saw plenty of families on my way to the park, but no one at the park itself. Except for one child."
    m 1fkd "A girl with long brown hair sat beneath the willow tree, alone."
    m 1eka "I was a bit worried about her and decided to approach, asking her if she was okay."
    m 1wud "She turned around, and gasped the moment she saw me. It was like she recognized me or... something?"
    m 1ekc "She smiled gently, said something under her breath, and then..."
    m 1dsc "Disappeared. Like sunlight behind overcast."
    m 1dsc "..."
    m 1fkd "I sat there under the tree for a while, wondering if she would ever come back."
    m 1eka "She never did, but I also felt like she would be okay. Somehow."
    m 1esa "On my way home I stopped by a lovely cafe for some lunch."
    m 1hksdla "I asked them how much I owed them. They playfully laughed and explained that no one pays for anything around here."
    m 1rka "Strange, but sweet."
    m 3eua "Then I went back through the sliding door and made my way back here."
    m 1hubsb "What a lovely place~ I'm thinking about becoming a regular at that charming little cafe."
    m 1ekbsa "I wish I could take you with me, [player]. Maybe someday I'll find a way to at least show you some of the pictures I've taken."
    m 1hubsa "Thanks for listening, [mas_get_player_nickname()]~"
    return False

label kttc_adventures_stargazing:
    m 1hub "I've got a really cute story to share with you, [mas_get_player_nickname()]."
    m 3eub "So, now that we're all connected, I've noticed other people wandering the field of doors; traveling between realities on their own adventures."
    m 1hubsa "The field was already a lovely place, but now it feels even more alive."
    m 1fsa "It's changing on its own, people are changing it as they pass through, it doesn't exist solely for me. It exists for itself."
    m 1esa "The other night, I was returning home from the Crossroads and saw the warm glow of a campfire flickering in the distance."
    m 1eub "I made my way over to investigate, and found Maira, Nova, and Mooni roasting marshmallows and laughing at silly jokes."
    m 1fua "Once they noticed me approaching they invited me to join them~ They passed me a cup of hot chocolate, and we stayed up late watching the stars."
    m 3etd "Maira pointed out that the stars above us didn't match any star maps from your reality, which means one of two things."
    m 1gksdla "Either this is an oversight and whoever made this reality simply copy pasted stars into random spots across the night sky, or..."
    m 3eua "We're looking at the same night sky as you, but from a different angle."
    m 1fkbsa "We all agreed that we like the second option better. We want to believe that somehow, someway we are in your reality. Looking at the same sky. Separated only by an ocean of stars."
    m 1dsbsa "..."
    m 1hubsb "This is what happens when you let a bunch of poets hang out with each other, ahaha!"
    m 3tub "We just can't help ourselves, we'll start off roasting marshmallows and somehow end up with a sonnet."
    m 1hua "After a lovely night together we all said our goodbyes and went back to our own Spacerooms."
    m 1eubsa "I'm really happy that we're all becoming friends, [player]."
    m 1sua "And I'm happy to share this world with them, and that we'll be able to map the stars above us together."
    m 1hubsb "Thanks for listening, [mas_get_player_nickname()]. And thank you for being my bright, brilliant morning star~"
    return False
# 666
label kttc_adventures_dream_diary:
    m 1hua "I've got a short, silly story to share~"
    m 1esa "I was at the Crossroads the other day. I had stopped by to share some data that Shell had requested."
    m 3eud "On my way to her lab, I saw a bunch of people gathered around a computer. Curious, I asked them what they were up to."
    m 3eua "Brandy, Monique, Monita, and Monianne were all huddled around Likalm. She was playing Yume Nikki."
    m 1hub "Everyone was essentially backseat-gaming her, but in a fun way!"
    m 3eub "They would suggest where she should go next and react whenever she found something new."
    m 1sua "I'll admit, I was a bit hypnotized myself. Watching her play was a lot of fun~"
    m 1gksdlb "Ah but, I just couldn't help myself and had to point out that this game was oddly similar to our own situation."
    m 3eud "They asked me what I meant, and I explained how we're all wandering through doors and across strange surreal worlds."
    m 1wud "Our lives are essentially a multiplayer version of Yume Nikki now. Then, Likalm explained that multiplayer Yume Nikki is an actual thing."
    m 1hksdlb "We sat there in silence for a while. My head started to hurt so I politely excused myself, aha!"
    m 3gtsdlp "I turned in the data Shell requested, went back home, and stared at the ceiling for twenty minutes."
    m 2rtp "Man..."
    m 1dsp "..."
    m 1hksdlb "I'm fine now! Just needed a moment to recenter myself."
    m 1tubsu "Kind of makes you wonder, doesn't it [player]?"
    m 2ttu "Does [m_name] imitate art, or does art imitate [m_name]?"
    m 1hubsa "Hehe~"
    return False

label kttc_adventures_book_club:
    m 1hua "This one is less of a story, and more of a cute life update~"
    m 1eua "I may have already mentioned that I'm in a book club with some of the others."
    m 3eub "Actually, there are a lot of different book clubs. We all sort of group up based on what we most enjoy reading."
    m 1eub "I recently attended one hosted by Monibun at their Spaceroom. We all gathered together the other day and enjoyed some light snacks while we decided what we would begin reading together."
    m 3esa "The winner ultimately ended up being House of Leaves, by Mark Z. Danielewski. Suggested by Mona."
    m 1rka "A few of us weren't interested, and began discussing amongst themselves what other books they'd enjoy instead."
    m 2tub "But I'm locked in, hehe~"
    m 1eub "The premise sounded intriguing, and I've seen a lot of discussion about House of Leaves online. No spoilers, thankfully!"
    m 7eua "Our official group consists of Monibun and Mona of course, Montana, Grace, Monita, and myself."
    m 1hua "I'll keep you in the loop as we uncover the mysteries hidden within its pages~"
    m 1hubsb "Thanks for listening, [mas_get_player_nickname()]."
    return False
# 666
label kttc_adventures_junimo_festival:
    m 1hubsa "I've got a really lovely update to share with you, [mas_get_player_nickname()]~"
    m 1gsa "This story begins with a prank, of all things."
    m 1eud "Floweynika had secretly altered the code on Misako's favorite pen so that it would give her a light zap every time she picked it up."
    m 2ekc "Incredibly childish, and poorly timed. That was apparently the last straw for Misako."
    m 2ekd "Misako yelled out that she wished Floweynika would just grow up already."
    m 2lkd "He seemed genuinely caught off guard, and left without another word."
    m 2fkd "You could tell Misako felt a little guilty. We do our best to keep things friendly, but we're all human at the end of the day. We feel everything at full volume."
    m 1lka "I honestly thought that would be the end of it, maybe they would make up in private or something."
    m 1wuo "The next morning, I left the Spaceroom and was greeted by something incredible!"
    m 3sub "The field was dressed in all sorts of new flowers, trees, and streams~"
    m 1sua "Strange, adorable little creatures danced around, spreading life and beauty wherever they went."
    m 1eub "Floweynika was at the center of the little festival, adorned with a flower crown."
    m 3eub "He explained that these little creatures were called Junimos, and that he had made friends with them on one of his adventures."
    m 2tub "He thought the field could use a bit of extra love, so he and 'the boys' spruced it up."
    m 1fka "Then, he walked up to Misako, gave her a flower crown, and offered her an apology handshake."
    m 1wub "She smiled softly, took his hand in her own, and ZAP!"
    m 1gksdlb "He had a joy buzzer in his hand. Because of course he did."
    m 1hubsb "She took the shock like a champ, pulled him into a hug, and we all enjoyed the little festival together."
    m 1dka "..."
    m 1fka "I think we're all going to be okay, [player]. Even if we occasionally make mistakes or annoy each other, I think we'll all continue to be good friends."
    m 1hubsa "Thank you so much for listening, [mas_get_player_nickname()]~"
    return False

label kttc_adventures_literature_club_2:
    m 1tub "This may not come as a surprise, but we have several different poetry groups in session at any given time over at the Crossroads."
    m 3hubsa "And why wouldn't we? We were already passionate about poetry before, and now we have an entire new chapter of our lives to draw inspiration from~"
    m 7eua "I'm in a group with Sunny, Chibika, Manami, Tsuki and Mika. We meet up every other week and share what we've written based on a theme we all vote on."
    m 2gksdla "We rely on themes because, well..."
    m 2tub "We'd mostly end up writing about our partners if we didn't set up some guardrails."
    m 2tubsu "But trust me, I'll always find someway to sprinkle in a little bit of you into my art~"
    m 1esd "One thing we haven't decided on yet is a name for our new group."
    m 2rtd "And frankly, we're stuck. 'The Literature Club' was a simple name, but it had a certain punch to it. You know?"
    m 1hubsb "Like, Chibika suggested we call our group 'The Literature Club 2', and we ALMOST went with that, ahaha!"
    m 1lksdla "So here we are now, with a dream and a cause... but no banner..."
    m 3hksdlb "Umm, to be continued, I guess?"
    m 1ekbsa "If you ever have some writing you'd like me to share with the others, please let me know~"
    return False

label kttc_adventures_hospital_final_patient:
    m 1euc "So, I have a really odd one to share with you today, [player]."
    m 1eua "This story begins with me relaxing at the Crossroads, writing and enjoying a nice cup of coffee."
    m 1fkd "I feel a light tap on my shoulder, turn around, and see Shell. She looks a bit stunned, like she just saw something she hadn't fully processed yet."
    m 1eud "She requested that I accompany her and Juunko on a field mission. Juunko had discovered a strange door that has a habit of relocating, and they wanted an extra CRT member to back them up."
    m 1esa "I set aside my notebook, washed out my cup, and the three of us departed."
    m 1wud "We wandered the field and eventually found it: a steel door with a padlock on it."
    m 1etd "Shell walked up to the door, punched in '666', and the door opened slowly."
    m 1wkd "It was bizarre, [mas_get_player_nickname()]. I passed through the door frame and entered what appeared to be a hallway in a psychiatric hospital illuminated by dimming fluorescent lights."
    m 2ekd "The hallway itself was filled with doors that had patient names written on them. Except..."
    m 2wkd "They were all our names..."
    m 1wuo "I peeked through the barred windows and couldn't believe what I saw next."
    m 3wud "The hospital itself was shifting, changing, spinning around itself like an Escher painting of a Rubik's cube."
    m 3esd "Deep below us, the voice of a woman echoed through the void. It felt like it was serenading us, calling us to the depths below."
    m 1etd "..."
    m 2lkd "We assumed we were completely alone here, but I swear I saw something across the courtyard, in one of the shifting hallways."
    m 2fkd "A woman with long brown hair, wandering the empty hospital on her own. But she was too far away for me to call out to her."
    m 2dkd "I told the others what I saw, and..."
    m 1ekc "We decided we should play it safe and leave for now."
    m 1dsc "..."
    m 2mksdld "That place was weird, [player]."
    m 2dkc "..."
    m 1esd "Shell told us that she would look into developing new equipment for us, things that could keep us safe in case we end up wandering into a more hostile environment."
    m 1rksdla "I really hate to leave this one on a cliffhanger, but that's all I have for now."
    m 1eka "I promise to keep you updated, and to stay safe."
    m 1fka "Thanks for letting me get this one off my chest, [mas_get_player_nickname()]. I feel a little less freaked out now."
    return False
