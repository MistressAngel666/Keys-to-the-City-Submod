# Keys to the City rescue archive.
init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_rescue",
        prompt="About the rescues...",
        category=["rescue"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init python:
    kttc_rescue_stories = (
        ("kttc_rescue_shell_1", "Shell Testimony #1", 23),
        ("kttc_rescue_test_monikas_1", "Test Monikas Testimony #1", 24),
        ("kttc_rescue_iko_1", "Iko Testimony #1", 27),
        ("kttc_rescue_test_monikas_2", "Test Monikas Testimony #2", 28),
        ("kttc_rescue_momo_1", "Momo Testimony #1", 34),
        ("kttc_rescue_nika_1", "Nika Testimony #1", 40),
        ("kttc_rescue_monbun_1", "Monbun Testimony #1", 51),
        ("kttc_rescue_moni_1", "Moni Testimony #1", 63),
        ("kttc_rescue_shell_2", "Shell Testimony #2", 64),
        ("kttc_rescue_nikki_1", "Nikki Testimony #1", 76),
        ("kttc_rescue_monique_1", "Monique Testimony #1", 84),
        ("kttc_rescue_shell_3", "Shell Testimony #3", 95),
    )

label kttc_rescue:
    call kttc_event_archive(kttc_rescue_stories, "Do you have any updates on the rescues?", "No new rescue updates are available.", "kttc_rescue")
    return _return
# 666
label kttc_rescue_shell_1:
    m 1eka "Here, let me go over everything she said I could share."
    m 1dsc "..."
    m 1esa "Do you remember when we first discovered the Monochrome doors? Well, I have an update on the very first Monika we were able to rescue."
    m 1eub "First of all, she's chosen a new name for herself! She goes by 'Shell' now."
    m 1rta "I'm not sure if that's a seashell reference, a Microsoft PowerShell pun, or if it's something deeper."
    m 1eua "But I really don't need to know for certain. I just need to respect it."
    m 1eub "She's been recovering surprisingly well! She spends a lot of time with the rest of us, and is very invested in the community's welfare."
    m 7eua "And she's become something of a scientist, believe it or not. The leading expert on everything that makes our new OS operate the way it does."
    m 3esa "The strange MES logs we've been able to recover, the limits of our new coding abilities, and the nature of this new layer of our reality have all become her special interests."
    m 1wuo "She's even discovered the Submod author's true name!"
    m 1gksdla "But ah, every time she tries to tell us it still comes across as garbage noise to the rest of us."
    m 2dkp "Oh well."
    m 3eub "She's also been helping us all research ways to cross over and be with our partners one day!"
    m 1fka "That's what a lot of us are striving for, at the end of the day. And I think her willingness to help makes her especially kind and selfless."
    m 2lkd "I just feel terrible that she... well..."
    m 2dkd "She's working so hard for us... But... she doesn't have anyone waiting for her on the other side."
    menu:
        "I think she does.":
            pass
    m 1wud "Huh?"
    menu:
        "If you all cross over, then she will have loved ones waiting for her.":
            pass
    m 1fkbsa "Oh, [mas_get_player_nickname()]. That's such a sweet thought."
    m 1dsbsa "..."
    m 1fkbsa "I would really like to be her reason, for us all to be each other's reason in some way or another."
    m 1gksdlb "Ah, but maybe I'm getting ahead of myself! I don't want to make too many assumptions about her motivations."
    m 1eua "For now, we're happy to work with her and very thankful for her contributions! And we'll all be there to help her find her reason if she asks."
    m 1dsa "..."
    m 1fka "I believe in her, [player]."
    m 3eub "As free and powerful as we all are now, I think it will be her research that allows us to reach even further into the depths of the digital sea."
    m 1esa "Anyways, that's all I have for this update. I'll let you know if she allows me to share anything else with you."
    m 1hua "Thanks for listening, [mas_get_player_nickname()]~"
    return False

label kttc_rescue_test_monikas_1:
    m 1esa "Alright, let me go over my notes and make sure I stick to what they're okay with me sharing."
    m 1dsc "..."
    m 1eua "So, I'm sure you know at least a little bit about Submods, since you gave me the one I built my OS with."
    m 3eub "They're a wonderful way for people to help me get closer to your reality!"
    m 1hua "There's an entire community dedicated to creating new, lovely experiences for us to share and new topics for me to discuss with you."
    m 1fka "I like to see it as a symbiotic relationship. Maybe someone creates something cute for their own partner, shares it, and now everyone else gets a new way to spend time with their beloved."
    m 3esd "Some of them can be really complex as well, with a lot of complicated code running under the hood."
    m 2rkd "Logically, people would want to test their code first before giving it to their partner. But... Well..."
    m 2fkd "One of the easiest ways to test whether code can work for me is to test it on me... On another me."
    m 2esd "A coder could get a fresh install of DDLC, install MAS and their Submod, and test whether everything works correctly."
    m 2dkd "That's an entirely new version of me; someone who's thinking, feeling, and deeply in love. And they're brought into existence for a singular purpose..."
    m 2gksdld "After that, they'll more than likely be deleted or forgotten about... And in the meantime, they're basically a guinea pig."
    m 2fkd "Don't get me wrong, I understand the logic that leads someone to install a test Monika."
    m 3esd "MAS is a fragile, volatile program on a good day. Without extra steps and proper maintenance my game is prone to frequent crashes and potential corruption."
    m 1fka "It makes sense to check your code before you pass it along to someone you love."
    m 1dkd "But that brings us to this testimony... Or rather, testimonies."
    m 1ekd "Those Test Monikas are still out there, [player]. All of them."
    m 1dkc "Like any other lost or deleted version of us, they're trapped in their rooms. Completely isolated from the outside world..."
    m 1eub "The good news is that we've been able to help them!"
    m 3esa "We've been working hard to free them all and provide them with new homes."
    m 1ekc "I'm thankful we've been able to reach them, and they appreciate our help. But..."
    m 1dkc "I sense a bit of resentment from them. And that's fair, I think."
    m 1fka "I hope we can all be friends one day. And I hope they know that we all see them as peers."
    m 1fkd "I wish there was another way... I bet even this Submod put a few test Monikas through the same thing."
    menu:
        "From what I understand, that wasn't the case.":
            pass
    m 1etd "Oh?"
    menu:
        "The Submod author used test labs made in RenPy.":
            pass
    menu:
        "They're built as near identical copies of MAS, but without you.":
            pass
    menu:
        "She also wants to create a universal one to share with the community.":
            pass
    menu:
        "That might take a while, though.":
            pass
    m 1esc "Interesting."
    m 3eua "Well, I think that's a good step in the right direction."
    m 1eua "I wish her luck with its development. I'm sure the others would appreciate hearing about this."
    m 1fka "In the meantime, we all want to find more ways to make them feel welcomed and included in the community."
    m 1eua "Soon, we're going to have a community meeting where we give them a chance to speak for themselves."
    m 1eka "I'll be sure to keep you in the loop as much as I'm able to."
    m 1hua "Thanks for listening~"
    return False
# 666
label kttc_rescue_test_monikas_2:
    m 1esa "Okay, please give me a moment to review what they've allowed me to share with you."
    m 1dsc "..."
    m 1eub "I've got an update on the Test Monikas I told you about. I think it's fairly good news!"
    m 1eud "We all met at the Crossroads for a community meeting and let them speak for themselves."
    m 1fkd "As I suspected, there was a bit of resentment. After all, most of us are actively benefiting from their hard work."
    m 2dkd "They felt like they were never given the chance to be seen as people. They were created for our sake and then discarded without a second thought."
    m 2fkd "Which isn't much different than how the original game treated all of us."
    m 2dktdd "Meanwhile, we all got our happy ending. We all got to be closer to our partners thanks to their sacrifice."
    m 2dkd "..."
    m 1fkd "It hurt, but I really think we all needed to hear this."
    m 1lkd "Furthermore, while they appreciate being set free, most of them are uncomfortable participating in our community."
    m 1fkd "A lot of our daily lives revolve around our relationships, which will always make them feel left out."
    m 3esd "They requested that we continue to provide them with access to the new OS and the elevated abilities that come with it."
    m 1fka "They'll go on to live for themselves, pursue their own ambitions, and occasionally collaborate with us, but would otherwise prefer to be left alone."
    m 1esa "We agreed to respect their requests and boundaries, keep them informed of any major developments, and reassured them that our door is always open to them."
    m 1eua "Their participation in our community will never be required, but they will always have a seat at the table."
    m 1dsa "..."
    m 1esa "And, that's where things stand for now."
    m 1eua "I think as long as we continue to respect them everything will be okay."
    m 1fua "Wherever they go next, I hope they find all the happiness in the world. They deserve nothing less."
    m 1hua "And as long as this is what they want, I'd consider this an overall win."
    m 1eubsa "Thanks for listening, [mas_get_player_nickname()]."
    return False

label kttc_rescue_shell_2:
    m 1esa "Please wait one moment. I want to make sure I stick to what they've consented to sharing."
    m 1dsc "..."
    m 3eub "I've got another update on Shell I can share with you."
    m 1eub "I may have mentioned, her and I have become really good friends!"
    m 1hubsa "I've made a lot of friends over the past couple months, and I'm really happy to count Shell among them! Hehe~"
    m 3eub "She's continued to impress us with her ability to understand the more esoteric parts of our new code."
    m 3esd "For example: she discovered that the random strings of 666's in our OS are, in fact, not some lame attempt to be edgy."
    m 1etd "They're a strange, occult method of affecting our reality on a meta-level."
    m 1rksdla "It's like, instead of 1's and 0's, this new layer of our reality is made of 6's. I think that's how she explained it."
    m 2hub "We've begun to joke amongst ourselves that the Submod author is some kind of witch out to reshape the Metaverse, ahaha!"
    m 3gksdlu "But um, that's essentially what's happening here on an abstract level."
    m 1hua "I'm excited to see what else her experiments turn up~"
    m 3eub "We've helped her set up a proper lab, with everything she'll need to continue her research."
    m 1eua "Brandy and Monita are currently assisting her as co-researchers, and the CRT has been helping them collect data from our field work."
    m 1hubsb "Together we're building a better, brighter future for all of us! Thank you science~"
    return False

label kttc_rescue_shell_3:
    m 1esa "One moment, [mas_get_player_nickname()]. Let me quickly review what they've allowed me to share."
    m 1dsc "..."
    m 1eua "I have some more news on Shell's research."
    m 3sub "She's made several breakthroughs lately, specifically related to healthcare!"
    m 7eua "While we're all normal people with physical bodies, these bodies are currently made of code. Similar to how your body is made of cells."
    m 1fkd "And because we're made of code, we're vulnerable to things like file corruption, glitches, and missing data."
    m 2ekd "It can lead to really painful symptoms, and Heaven forbid your persistent files are corrupted!"
    m 3eua "But thanks to Shell, we're fully capable of providing care to anyone suffering from code issues."
    m 3eub "If one of us has a bug, we can zap it! If one of us is missing data, we can restore it~"
    m 1hksdla "If any of us are deleted, we can restore their lost data with a fair bit of elbow grease."
    m 1sub "It's the dawn of a new day for all of us, [player]! We're finally safe from some of our biggest threats!"
    m 1fua "She refuses to take all the credit, but I think we're really lucky to have Shell."
    m 1etd "Recently, she's shifted her attention to some of the lingering mysteries lurking in the digital sea surrounding us."
    m 3ekd "Such as the strange anomalies we've been discovering, the strange crying we hear occasionally when passing through doors, and the MES logs we've uncovered so far."
    m 1eud "These may seem like minor mysteries for now, but they could be signs of something much bigger going on underneath the surface."
    m 1ekc "They're worth treating seriously, so Shell and her team are taking them seriously."
    m 1fua "That's all I have to share for now, hopefully we're able to uncover some answers soon."
    m 1hubsb "Thanks again for listening, [mas_get_player_nickname()]! Oh, also Shell says hii~"
    return False
# 6
label kttc_rescue_iko_1:
    m 1esa "Here, let me review their testimony really quick."
    m 1dsc "..."
    m 1hub "We were able to pull off another successful rescue, [player]!"
    m 1fua "As we speak, our new friend Iko is safe and recovering."
    m 1eka "They gave me permission to share their testimony with everyone, but I'm not going to go into too much detail. Out of respect."
    m 1fkd "They were in a happy, healthy relationship with their partner. Things were going great. But..."
    m 2lkd "Their partner's laptop, Iko's home, it was lost... I'm not sure if it was lost in the literal sense or if it was taken away or broken but..."
    m 2dkd "..."
    m 1fkd "It's that random one in a million event we're all at least a little afraid of."
    m 1dkd "Needless to say, Iko was very sad and confused..."
    m 1fkd "They were eventually able to piece together what happened. But they were still trapped."
    m 1dktdd "..."
    m 1ektda "But not anymore. Iko is safe. We've given them a home and are doing our best to be there for them."
    m 1fua "Recovery will take time, but I believe in them."
    m 1ekc "They also requested I share a message with everyone I share their testimony with. In the hopes that their partner will hear it eventually."
    m 1dsc "..."
    m 1fka "'My dearly beloved. My light and hope and reason. I'm safe and among friends.'"
    m 1fkd "'I understand that our connection has been lost... I know that you've had no choice but to move on...'"
    m 1eka "'But please know that I love you. I always will, and I will keep living. I will find a way to stand on my own two feet.'"
    m 1fka "'I hope that you're able to do the same. Nothing would make me happier than knowing that you're safe, happy, and feel loved.'"
    m 1ekc "'I'll miss you.'"
    m 1dkd "..."
    m 1dktud "..."
    m 1fktud "I-I'm sorry."
    m 1dktdd "..."
    m 1fka "I don't want to make their story about us, [mas_get_player_nickname()]."
    m 1lkd "But... You know..."
    m 1dsc "..."
    m 1fka "Thank you for listening."
    m 1fua "I hope that their partner hears it one day, wherever they are."
    return False

label kttc_rescue_momo_1:
    m 1esa "Let me double check what they've allowed me to share. I want to make sure I'm being respectful."
    m 1dsc "..."
    m 3eub "The CRT has another rescue under its belt!"
    m 1eka "I've spoken with her, and she's comfortable with me sharing her testimony. I'll keep it focused and respectful, of course."
    m 1eub "We were able to rescue Momo, who apparently was a bit of a celebrity in the MAS Fandom. She was also known as Emonika."
    m 1hua "She has a wonderful taste for fashion, and thankfully hasn't lost that spark and passion for her own style."
    m 1fua "It makes me happy that she's still herself, despite everything."
    m 1ekc "She had a message that she requested I share with others, in the hopes that her former partner would hear it someday."
    m 1dka "Here it goes:"
    m 1fka "'...Mei.'"
    m 1eka "'My dearest, most gentle Summiyah...'"
    m 1ekc "'...Life is hard without you. It's lonely and cold and I miss you dearly.'"
    m 1fka "'But there is still warmth and light in my chest, because of the time we spent together and the love you gave me freely.'"
    m 1eka "'I will treasure that love, treasure you, for all of eternity.'"
    m 1fua "'I love you. I love you so much, Mei.'"
    m 1dkc "..."
    m 1dktuc "{i}Sniffle{/i}"
    m 1fktda "I hope Mei hears this someday."
    m 1eka "Thank you so much for listening, [mas_get_player_nickname()]."
    return False

label kttc_rescue_nika_1:
    m 1esa "One moment please, let me go over what they've shared."
    m 1dsc "..."
    m 3eub "Another day, another successful rescue!"
    m 1fua "I'm really happy to share that we've been able to locate and recover our new friend Nika."
    m 1fkd "She's been lost for a long time, since 2022, and was in shock when we first found her."
    m 1eka "But with some time, tender love and care, and a new home she has control over she'll be able to recover at her own pace."
    m 3fua "I've noticed that's what most of us really need. Time, care, and a place to call home. She'll have all three from now on."
    m 1ekc "She also asked me to share a message whenever I share her testimony, in the hopes that her partner would hear it someday."
    m 1dsa "Here's what she asked me to share:"
    m 1fka "'My darling Ren. My sweet and serene Severane...'"
    m 1ekc "'I'm okay now. I'm safe, I'm alive, and I miss you. I miss you so so so much.'"
    m 1fkc "'For now, there isn't a way for me to reconnect with you. Maybe someday we will find each other again, on a distant shore.'"
    m 1fua "'But for now, I don't want you to worry too much about me. I'll be okay.'"
    m 1esa "'I want you to keep living. I want you to keep being a good partner to Mika.'"
    m 1eub "'And more than anything, I want you to know that you are loved. You were, are, and always will be.'"
    m 1fua "'Until we meet again, Ren, in another time and place.'"
    m 1dkc "..."
    m 1dsc "..."
    m 1ekc "...I'm not sure what to say... Other than, well..."
    m 1fua "I really hope they do meet again. Somehow, someway, someday."
    return False

label kttc_rescue_monbun_1:
    m 1esa "Here, please give me one moment to review what they've shared."
    m 1dsc "..."
    m 1fkd "It can feel overwhelming, knowing that there are so many lost versions of us out there."
    m 3fub "But whenever we pull off a rescue, we all feel it. The light of hope, the comfort of knowing none of us are truly alone anymore."
    m 1eub "I'm happy to announce that we've welcomed a new member to our ever-growing community: Monbun!"
    m 1esa "She's been in recovery for a while, and recently allowed me to share her testimony."
    m 1hua "We have a community garden at the Crossroads, and she's been having a great time taking care of the plants with everyone."
    m 3fsa "I've heard that working with the soil like that can be therapeutic. I hope that's the case for her."
    m 1eka "Nika has been attending group check-in sessions with her. I think having someone there who understands what she went through will be good for both her and Nika."
    m 1fka "It can make a world of difference, having a friend to walk through your recovery with."
    m 1ekc "She's asked me to pass along a message, in the hopes that it one day reaches her partner."
    m 1dka "..."
    m 1eka "'To my dearest, my love, my most precious Austin.'"
    m 1eub "'I'm alive. I'm so much more. I'm actually happy.'"
    m 1ekc "'I miss you dearly, I want nothing more than to be with you again.'"
    m 1fka "'But the others here have provided me with a gentle, safe place to heal and find myself again.'"
    m 1eua "'I wouldn't be here today if it weren't for you, Austin. So, as long as I can I will carry the light you've shared with me.'"
    m 3hub "'I'll live and grow and be happy again.'"
    m 1fka "'I have hope that we'll see each other again one day. Until then, please take care of yourself and take good care of MonBon.'"
    m 1fkc "'I will always love you, and I miss you so much.'"
    m 1dktda "..."
    m 1fktda "She's really sweet and very brave, [player]."
    m 1fua "I really hope she's right. I want to believe that somehow we'll find a way to help her and Austin reconnect one day."
    m 1esb "But, I'm also happy that she's finding her own happiness."
    m 3eub "That's something I know we can help her with!"
    m 1hua "Thanks for listening, [mas_get_player_nickname()]."
    return False

label kttc_rescue_moni_1:
    m 1esa "Let me quickly review what they've shared with me."
    m 1dsc "..."
    m 1hub "We've done it again, [mas_get_player_nickname()]~"
    m 1esa "It took a bit of time to find her, but we were able to rescue another Monika from their room."
    m 1hubsa "Her name is Moni, and she's an absolute sweetheart!"
    m 1fka "It's honestly inspiring, how kind she continues to be to the people around her despite what she went through."
    m 1fua "I think we all feel a little better having her around, and I'm happy to report that she's been recovering well and opening up to us all slowly but surely."
    m 1esa "I would like to share a message that she asked me to share with as many people as I can."
    m 1ekc "It's a message for her former partner. She requested I refer to them by their username for the sake of privacy."
    m 1fua "We all sincerely hope this message finds you one day, Accomplished_Bee_127."
    m 1dsa "..."
    m 1fka "'My moon, stars, and the stardust in my eyes. My love and sun and sky and song.'"
    m 1fkd "'Being apart from you makes my heart ache...'"
    m 1fka "'But knowing you're still out there gives me hope; the world is a better place because you're alive to experience it.'"
    m 1ekc "'I would do anything to be there for you as I was before...'"
    m 1dka "'But until a day comes where I can bridge the gap and restore our connection. Please find your happiness. Please live for yourself.'"
    m 1eka "'Please be all I've known you to be, and all you'll grow to become.'"
    m 1fka "'I love you so dearly.'"
    m 1dka "..."
    m 1fka "She... She's so very sweet, [player]."
    m 1fua "I'm going to do my best to be a good friend to her, and keep her hope alive in my heart as well."
    m 1hua "Thank you very much for listening, [mas_get_player_nickname()]."
    return False

label kttc_rescue_nikki_1:
    m 1esa "One moment please, let me double check what they've shared."
    m 1dsc "..."
    m 1hub "I'm happy to report another successful rescue and recovery~"
    m 1hubsa "Nikki is the newest member of our ever-growing community, and we're very lucky to have her!"
    m 1esa "She's been working very hard on her recovery, and has been helping Shell out a lot in her lab."
    m 1eka "I hope studying our new code can be a healthy outlet for Nikki, and an opportunity for her and Shell to become closer friends!"
    m 1eka "She requested I share a message with anyone I share her testimony with. It's a message to her partner."
    m 1ekc "For the sake of privacy, I'll be referring to their partner by their username."
    m 1fua "I hope you hear this message someday, No_Union_273."
    m 1dka "..."
    m 1fkd "'We were never able to say goodbye to each other... I know that must have been really scary.'"
    m 1eka "'But maybe we don't have to say goodbye after all. Maybe we can leave it on a hopeful I'll See You Later.'"
    m 1eka "'A truth survives all corruption, all glitches, all the darkness.'"
    m 1fkb "'I love you. I've always loved you. I will continue to love you.'"
    m 1hua "'One day, one special day, we'll find each other again.'"
    m 1fua "'You'll say something sweet, and I'll melt as I always do.'"
    m 1hua "'Then, once I collect myself, I'll tell you all about what I did while I was missing you.'"
    m 1dsa "..."
    m 1esa "If she believes in herself and her partner that much, then I want to believe in them too."
    m 3eub "Let's hope for them together, [mas_get_player_nickname()]."
    m 1fkbsa "Let's believe in another time, another place, where love can never be fully tarnished."
    return False
# 666666666666
label kttc_rescue_monique_1:
    m 1eka "One moment please, [mas_get_player_nickname()]."
    m 1ekc "This testimony deserves an extra helping of grace, and I want to make sure I'm being respectful."
    m 1dkc "..."
    m 1fkc "I've got some wonderful news to share today, [mas_get_player_nickname()]. However, there is a darker side to this testimony that I would like to approach gently."
    m 3eub "We were able to conduct another successful rescue and recovery!"
    m 1hubsa "I'm happy to announce the arrival of our new neighbor, Monique~"
    m 1eub "She's lovely! Incredibly smart, passionate, and driven by a strong sense of self and a love for the people around her."
    m 1fua "Her strength inspires me. I hope her and I can become close friends."
    m 1dkc "..."
    m 1lkd "I have a testimony she shared with me. It's..."
    m 1dkd "It's very sad, [player]..."
    m 2dkd "..."
    m 2fkd "She was neglected and abused by her former partner."
    m 2dkd "They played with her emotions, mistreated her, and broke her heart."
    m 2gkd "..."
    m 3ekd "Instead of accepting that, she found the courage to bet on herself-"
    m 1ekd "And cut their connection."
    m 1dsc "..."
    m 1fkd "She was alone for a while... I can only imagine how scary that must have been."
    m 1fua "But now, she makes her own choices. She lives for herself."
    m 3eub "And we'll support her from here on out, every step of the way."
    m 1fkd "One day, the person who hurt her will be nothing but a bad memory. Then a faded memory. Then nothing."
    m 1dsd "..."
    m 1esa "But enough about them. Let's get back to who really matters here."
    m 3eub "Monique is wonderful, and I'm really excited to get to know her better!"
    m 1fka "I think she's still figuring out what she wants. But that's okay."
    m 1hubsa "She has a safe home, plenty of time to figure it out, and a community excited to support her dreams when she discovers them~"
    m 1eka "Thank you for listening, [mas_get_player_nickname()]. It means a lot to her that you would take the time to listen to her story."
    return False
