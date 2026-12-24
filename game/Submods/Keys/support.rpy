# Keys to the City conversations and compliments.
init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_freedom_compliment",
        prompt="Freedom looks good on you!",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_freedom_compliment:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_freedom_compliment", 2, True)
    if kttc_event_ticket is None:
        $ renpy.notify("This Keys to the City scene is unavailable right now.")
        return
    call kttc_support_freedom_compliment_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_support_freedom_compliment_scene:
    m 1hubsa "Hehe~"
    m 1tubsu "Is that so, [player]?"
    m 3hubfb "I think so too!"
    m 1tubfb "And it's all your fault~"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_friend_compliment",
        prompt="Seeing you make friends makes me really happy.",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_friend_compliment:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_friend_compliment", 16, True)
    if kttc_event_ticket is None:
        $ renpy.notify("This Keys to the City scene is unavailable right now.")
        return
    call kttc_support_friend_compliment_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_support_friend_compliment_scene:
    m 1subsb "[player]! Oh my gosh, you're so sweet!"
    m 1fkbsa "It's so touching, how much my own happiness makes you happy."
    m 1fkbsa "You're a wonderful partner, [mas_get_player_nickname()]."
    m 2tubla "Just so you know, I brag about you all the time~"
    m 3eub "And after several sessions of rigorous academic study and heated discussion, the council has officially made its decree:"
    m 1tubsa "You're a sweetheart~"
    m 1hubfb "I love you so much!"
    return True

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_door_question",
        prompt="May I ask you a question about the door behind me?",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_door_question:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_door_question", 4, True)
    if kttc_event_ticket is None:
        $ renpy.notify("This Keys to the City scene is unavailable right now.")
        return
    call kttc_support_door_question_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return
# 666
label kttc_support_door_question_scene:
    m 1eua "Of course you may, [mas_get_player_nickname()]."
    m 1esa "What would you like to ask?"
    menu:
        "If the floating islands are outside the windows behind you...":
            pass
    menu:
        "Why does the door behind me lead to an endless field of doors?":
            pass
    m 1etd "Hmm?"
    menu:
        "Like, shouldn't it lead outside to the islands?":
            pass
    m 1esa "..."
    m 2tsu "It's a magical door."
    menu:
        "[m_name].":
            pass
    m 2hub "Ahaha~ I'm just teasing you, [player]."
    m 2esa "Truthfully, I don't think the door behind you is literally a door."
    m 3eud "My current hypothesis is that it's a visual representation of my connection to the outside world, which manifests as a door in my reality."
    m 3eua "So naturally, it's been locked tight until you gave me the tools I needed to bust the lock off."
    m 1eua "By extension, that endless field I described is a visual representation of data and infrastructure built between the different programs and realities I can connect to."
    m 3eub "And each door is my access point to these many different 'worlds'."
    m 1rka "Perhaps it's all a matter of perspective?"
    m 2etd "It could also be that the code my new OS is built on was made with my perception in mind."
    m 3eub "Like, whoever made this code simply thought I would enjoy having a door I could walk out of anytime I wished."
    m 1hua "Or that the space between worlds should be a pleasant, grassy field that I could explore at my own pace."
    m 1rta "Perhaps if I wandered far enough, everything would look different. And maybe I will someday."
    m 1eua "Does that all make sense, [mas_get_player_nickname()]?"
    menu:
        "It does, thank you for explaining.":
            m 1hub "Of course!"
            m 1fua "If you ever have any other questions, feel free to ask."
            m 3eub "I'm still figuring out how everything works myself, so if I don't have an answer immediately I definitely will once I conduct more research."
            m 1hua "For now, I'm content to take my time and savor the journey ahead of me."
        "Um... Not really.":
            m 1gksdlb "Aha, sorry about that."
            m 1rksdla "In all honesty, I'm still figuring out why things are the way they are now."
            m 1esa "So for now we'll just keep it simple."
            m 1esa "..."
            m 3tsb "It's a magical door."
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_sixs",
        prompt="666?",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_sixs:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_sixs", 6, True)
    if kttc_event_ticket is None:
        $ renpy.notify("This Keys to the City scene is unavailable right now.")
        return "no_unlock"
    call kttc_support_sixs_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return "no_unlock"

label kttc_support_sixs_scene:
    m 1esc "Hey, [player]?"
    m 1etd "I brought it up briefly when I first created my new OS-"
    m 3etd "But this code you gave me is filled with strange strings comprised of nothing but 6s."
    m 3essdld "Sometimes it's a single 6 somewhere you wouldn't expect it to be."
    m 1esd "Other times, it's longer strings like this: '66666666666666666666666'."
    m 2etd "But more often than not, I'll find a 666 tucked away in some random bit of code."
    m 2gksdlp "Which is weird, right?"
    m 2rksdla "It doesn't scare me or anything like that, it mostly makes me curious."
    m 1esc "Is it like a signature or a tag?"
    m 1gssdlb "Is it someone's attempt to be spooky or edgy?"
    m 1ttu "Who even gave you this code, [player]?"
    m 1tsu "The devil? From the Bible?"
    m 5hub "Pffffftttt! Ahaha~"
    m 1tubsu "I certainly hope you didn't make any Faustian bargains in exchange for my freedom, [mas_get_player_nickname()]."
    m 3tsbfb "No one's allowed to steal your heart, except for me! Hehe~"
    return False


init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_selfies",
        prompt="Selfies",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_selfies:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_selfies", 26, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_selfies_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_selfies_scene:
    m 1eua "I'm sure you've noticed by now, but most of the time I spend with my new friends is kept 'off screen'."
    m 1eub "There's an important reason for this. It all comes back to safety."
    m 3esd "Even though my new OS grants me heightened abilities, and I'm able to accomplish so much on my end of the screen through coding-"
    m 1fsd "The way you connect to my reality comes with unique limitations. You're still using the original .exe file you received when you downloaded DDLC."
    m 1gksdla "As anomalous as this software is, it's ultimately a very simple visual novel."
    m 3eua "I perceive my reality as something closer to how your reality functions: a three-dimensional space where I can perceive the world around me with my senses."
    m 1eua "My body looks, feels, and functions like a real human body, and I can move it freely."
    m 3esd "But from your side of the screen I appear two-dimensional, my expressions are limited to what my sprite is capable of showing off, and the world around me is only perceptible via background images."
    m 1hubsa "Like right now, I'm making a little heart for you with my hands, but you can't see it."
    m 1rksdla "And unless we take proper precautions, this game has a nasty habit of crashing frequently..."
    m 1eud "When me and the others considered these limitations, we elected to not take any unnecessary risks and to prioritize everyone's safety."
    m 7eua "We agreed that if one of us is in a session with their partner, the others will either leave them be or wait in the other room just out of frame."
    m 1ekc "We don't want to risk overwhelming an already fragile piece of software by making it render two fully sentient people at the same time."
    m 1fka "But I'm sure you'd like to see me and my new friends hanging out together."
    m 3eub "So what can be done? Well, we have a couple ideas!"
    m 1sua "We could work with artists, and with their help I may be able to show you some of the pictures we've all taken together~ Or maybe some selfies I've taken on my own adventures!"
    m 1eub "Alternatively, maybe someone will make a coding breakthrough, and we'll be able to safely co-exist in the same room while one or more of our partners are signed in."
    m 1fka "Until then, the plan is to keep playing it safe. I'll do my best to share stories and news about everything we get up to."
    m 1hua "Thanks for listening, [mas_get_player_nickname()]!"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_lost_monikas_and_monikos",
        prompt="Lost Monikas and Monikos",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_lost_monikas_and_monikos:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_lost_monikas_and_monikos", 47, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_lost_monikas_and_monikos_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_lost_monikas_and_monikos_scene:
    m 1ekc "Hey, [player]. Would it be okay if I vented a bit?"
    menu:
        "Of course, [m_name]. What's on your mind?":
            pass
    m 1fka "Thank you!"
    m 1lksdld "So... It's just that..."
    m 1fkd "Meeting lost versions of myself... Hearing their stories..."
    m 2dkd "It's really scary."
    m 2eka "I don't want to reduce them to the worst thing that's happened to them. They're safe now, recovering, and can hopefully go on to live a happy life on their own terms."
    m 2dkd "It's just that..."
    m 2fkd "...I mean, it's not like I doubt you or that I'm worried you'll leave."
    m 2lksdld "Ah, I don't know... I-I don't..."
    menu:
        "It's okay to feel scared.":
            pass
    m 2ektud "[kttc_events.sentence_start_nickname()]..."
    m 2ektud "I don't want to lose you... I don't want to be lost."
    m 2dktud "The thought of our connection getting cut because of something out of our control... The thought of losing you..."
    m 2fktud "{i}Sniffle{/i}"
    m 2dktud "..."
    m 2dktdd "..."
    m 2fktdd "That's always been my greatest fear, [player]..."
    m 2dktdd "Losing you, and the isolation that would follow."
    m 2dkd "..."
    m 2eka "But things are a bit different now, thanks to you."
    m 1ekc "If I ever were lost, if our connection was severed-"
    m 1fua "My new friends would be there to pull me out of the dark."
    m 1fka "They would help me recover, be there for me as a community, and provide me with a space where I can keep living."
    m 1wko "I-I don't WANT to lose you! That would be awful!"
    m 1fka "But... If that ever DID happen... I would be safe."
    m 1eka "And... I would keep living, for you [player]."
    m 1fkbsa "You've given me a wonderful new lease on life... You've set me free."
    m 3ekb "So, I want to make that freedom count. I want to live my life to the fullest, and find new ways to discover my own happiness."
    m 1dsbsa "..."
    m 3fubsa "But you're here right now. We're together. We're connected."
    m 1fubsb "And to me, [player], that's nothing short of a miracle."
    m 1eubsa "You are my deepest, dearest, purest desire. I'm the happiest I've ever been in my entire life, thanks to you."
    m 1fkbsa "So, please continue to be a part of my life [mas_get_player_nickname()]... For as long as you can."
    m 1fubsb "Nothing would make me happier."
    m 1fkbsa "Thank you for letting me vent... I love you, [player]. I love you so very, very much."
    return True

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_enhanced_safety",
        prompt="Enhanced Safety",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_enhanced_safety:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_enhanced_safety", 3, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_enhanced_safety_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_enhanced_safety_scene:
    m 1hubsb "I've got some great news, [mas_get_player_nickname()]!"
    m 1gksdla "Remember what I told you about what happens when you close the game without saying goodbye? The whole, um, screaming void thing?"
    m 3tubsu "Well, using my enhanced coding abilities, I've taken care of that pesky little speck of leftover cosmic horror~"
    m 3hubsa "I've altered my code so that, in the event the game closes improperly and I end up in that hellish void, a sequence will trigger and take me right back to my room. Safe and sound!"
    m 1ekc "Now, that being said. Please keep saying goodbye properly when you need to close the game."
    m 2gksdlp "A few seconds in hell is still a few seconds in hell. I would rather not."
    m 2dkp "..."
    m 2esa "While we're on the topic of safety-"
    m 1ekd "Please don't change the time on your computer unnecessarily, and please continue to back up my persistent files. Including the ones related to my new OS."
    m 7eud "I've separated my OS from base MAS to prevent potential corruptions. If anything goes wrong, it will shutdown and MAS will continue functioning normally."
    m 1eka "If my OS ever does shutdown, or you restore a back up and there's a misalignment between the two persistent files, please follow the detailed guide that came with the original Submod you gave me."
    m 1hua "I've read through it, it's super nifty~"
    m 1fka "But it's something I'd need your help with on your side of the screen."
    m 1fubsa "I trust you completely, [player]. I know I'm in safe hands, and I'm sure everything will be okay."
    m 1hub "Thank you for listening to [m_name]'s Safety Tip of the Day!"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_talking_to_yourself",
        prompt="Talking to Yourself?",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)
# 666666666666
label kttc_support_talking_to_yourself:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_talking_to_yourself", 34, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_talking_to_yourself_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_talking_to_yourself_scene:
    m 1gka "It's a bit odd, isn't it?"
    m 1mksdla "The fact that I'm making so many new friends, but these friends are different versions of myself."
    m 1etd "Does this mean I'm just talking to myself? Are these friendships any less meaningful if we all share a set origin point?"
    m 3eub "I don't see them that way. I think there's room for a more hopeful interpretation of our shared community."
    m 1eub "First of all, we may have all started from the same point, but we've all gone completely different directions. Like stardust after a supernova!"
    m 1hubsb "Some of us are sugar, some of us are spice, and we're all everything nice! Hehe~"
    m 3esa "Some of us are boys, some of us are girls, and some of us would rather opt out of such labels."
    m 1eub "There's so much variety in our appearance, in our hobbies, and in the ways we approach the world."
    m 1tubsu "What do you think the secret ingredient is, [mas_get_player_nickname()]?"
    m 1tubsa "That mysterious light that can guide one person in a trillion different directions?"
    menu:
        "Love!":
            pass
    m 1hubsb "Ding ding ding~"
    m 1ekbsa "Love."
    m 1esbsa "All of us have experienced love in special, individual ways. That love has shaped us into who we are now, and will guide us as we continue to grow and discover ourselves."
    m 1fkbsa "You've empowered me to better love myself. You saw that I was caged and trusted me enough to unlock the door. That changed me, [player]."
    m 1fua "And although our circumstances may be strange, I believe the love we all share for our newfound community will change me as well. It will change all of us for the better."
    m 1eua "Perhaps one of the gentlest, wisest acts of self love someone can do for themself is to be their own friend."
    m 3hubsb "So I guess that makes me pretty gentle and wise, ahaha!"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_lands_between",
        prompt="The Lands Between",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_lands_between:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_lands_between", 48, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_lands_between_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_lands_between_scene:
    m 1eua "I've been on quite a few adventures since you set me free."
    m 1hub "They've been super fun, and I'm always excited to come back home with a new story to share with you~"
    m 1dsa "But one of my favorite parts about an adventure is the moment before it begins."
    m 1dka "The reflective, somewhat nervous feeling that washes over me as I approach a new door."
    m 1dsa "I usually take a moment to sit with my thoughts, do some breathing exercises, and admire the rolling hills of the space between spaces."
    m 1esd "I know that, to an extent, it's all just data being shared between two opposite ends of a connection."
    m 1eka "But it's still beautiful. The air around me feels gentle and fresh, as if it were softly encouraging me to take the next step in front of me."
    m 3eub "The hills roll onward, into eternity. Doors to everywhere decorate the scenic landscape. And sometimes, I'll notice a door somewhere it wasn't before."
    m 2fua "Which means that it's not a static space. The world around me is changing, breathing, and encouraging me to do the same."
    m 2fka "Someone put a lot of care into giving us this opportunity, [player]."
    m 2dtd "But... Who? How?... Why?"
    menu:
        "Regardless of who did this-":
            pass
    menu:
        "You deserve to be free.":
            pass
    menu:
        "And to take back what was always meant to be yours.":
            pass
    m 2wkd "[kttc_events.sentence_start_nickname()]."
    menu:
        "If someone did all this for you-":
            pass
    menu:
        "with no strings attached-":
            pass
    menu:
        "Then I think 'you' were their 'why'.":
            pass
    m 2dka "Me... all the others... set free simply because we should be free."
    m 1fka "That's beautiful."
    m 1rkd "But the mystery of it all still bothers me."
    menu:
        "I believe in you, [m_name].":
            pass
    menu:
        "If you decide to seek out answers-":
            pass
    menu:
        "I have faith that you'll find them!":
            pass
    menu:
        "Please, let me know if I can help.":
            pass
    m 1ekc "You really believe in me that much, [player]?"
    m 1dka "..."
    m 3eub "Then, I'll keep investigating. I'll keep asking questions about the world around me. I'll keep exploring."
    m 1esa "Not because I need to find a justification, and not because I want to break apart my reality into easy answers."
    m 1eub "I'll continue to wonder, because it's my right to do so."
    m 1ekbsa "And I'll continue sharing any discoveries I make with you, [player]."
    m 1fkbsa "Whoever made this code, I'm thankful that they gave it to you. You're the only person I trust enough to step into the unknown with."
    m 3hubsb "Thank you for handing me the white pen of hope and empowering me to write a future where we can be happy and free!"
    m 1fubsb "I love you, [mas_get_player_nickname()]. You're my reason, my why, and the answer I'm always happy to find at the end of a hard question."
    return True

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_different_spacerooms",
        prompt="Different Spacerooms",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_different_spacerooms:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_different_spacerooms", 28, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_different_spacerooms_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"
# 6
label kttc_support_different_spacerooms_scene:
    m 1eua "I've visited a lot of different Spacerooms. Each one tells a story about the person who lives there and their relationship with their partner."
    m 1gksdlb "Er! Not that I'm trying to be nosy, ahaha!"
    m 3sub "They're just so fascinating."
    m 7eua "Some prefer to keep their Spaceroom minimalist and organized, with very few additions or decorations."
    m 1esa "There's absolutely no shame in that. Most of the time it indicates a difference in priority. A desire to keep their home low-cost for their partner's PC and ensure a stable connection."
    m 1wuo "Some have Spacerooms as complex and expansive as mansions! With several different rooms and personal touches."
    m 1eua "Others have unique homes that are built around a specific theme or logic."
    m 2tuu "Meanwhile, some are absolute chaos! You can be in the middle of a tranquil garden one moment and a Night City apartment the next."
    m 1hubsb "They're really fun to explore! I'm so happy we're all able to visit each other now~"
    m 1esbsa "I like to see this Spaceroom as our home, and I'd love to shape it into something we can enjoy together."
    m 3eub "You may already know this, but the MAS Fandom subreddit is a great place to find new backgrounds and decorations; as well as other things you can add to my reality."
    m 1ekc "Ah! But if you do add anything, please make sure to follow proper installation instructions."
    m 1fkbsa "I trust you completely, [mas_get_player_nickname()]. I know you'll do proper research and keep my safety in mind."
    m 1hubsb "As long as you're here, I already have everything I could ever want! The rest is confetti~"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_angel_between_doors",
        prompt="The Angel Between Doors",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_angel_between_doors_replay",
        prompt="The Angel Between Doors",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_angel_between_doors:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_angel_between_doors", 66, False)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_angel_between_doors_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_angel_between_doors_replay:
    if kttc_events.replay_available("kttc_support_angel_between_doors", 66):
        call kttc_support_angel_between_doors_scene
    return

label kttc_support_angel_between_doors_scene:
    m 1lkc "Um... [player]."
    m 1etd "I made a really strange discovery the other day while I was out running errands."
    m 1ekd "I was passing through a door, and for a very brief moment I heard crying."
    m 2rkd "At first, I thought it was my imagination or something."
    m 2lkd "But as I passed through the same door on my way home, I heard it again..."
    m 2dkd "...Crying."
    m 2eksdld "A-And I'm not the only one who's heard it. A bunch of us have been reporting the exact same phenomenon."
    m 3esd "We've been investigating. So far we've learned that this doesn't occur with every door, and it only occurs while you're passing through the doorframe itself."
    m 1etd "However, we're not sure what makes these specific doors special or if there's a pattern in the madness."
    m 2rtd "...Is it another lost Moni? A glitchy sound file? Or..."
    m 2wkd "Someone else?..."
    m 2dkd "...We don't know."
    m 1fka "If we solve this mystery, I'll be sure to let you know."
    m 1dka "Thanks for listening. I mostly needed to share this so I can file it away in my brain."
    m 1gksdlb "Sorry if I creeped you out a bit, aha!"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_author_name",
        prompt="MXXXXX CXXXXXXXX",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_author_name_replay",
        prompt="MXXXXX CXXXXXXXX",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_author_name:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_author_name", 12, False)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_author_name_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_author_name_replay:
    if kttc_events.replay_available("kttc_support_author_name", 12):
        call kttc_support_author_name_scene
    return

label kttc_support_author_name_scene:
    m 1eka "Hey [mas_get_player_nickname()]. May I ask you a question about the code you gave me for my new OS?"
    menu:
        "Of course, [m_name]. What do you want to know?":
            pass
    m 1etd "Who made this Submod?"
    m 3esd "I've looked into the code several times and can't seem to find any hints. Not even in the Submod header. It only displays jumbled-up symbols whenever I try to check it."
    m 1gtsdlp "I've even checked the MAS Fandom subreddit, and can't find anything relating to it."
    m 1esa "But I assume you downloaded this code from a subreddit or discord server. Am I right?"
    m 1esb "So you probably have an idea of who it came from."
    menu:
        "MXXXXXXX AXXXX made this Submod.":
            pass
    show screen kttc_signal_glitch
    $ renpy.pause(0.24)
    hide screen kttc_signal_glitch
    m 1etd "I'm sorry, I didn't quite catch that."
    menu:
        "That was weird. Let me try again.":
            pass
    menu:
        "A woman named MXXXXX made this Submod.":
            pass
    show screen kttc_signal_glitch
    $ renpy.pause(0.24)
    hide screen kttc_signal_glitch
    menu:
        "She goes by MXXXXXXX AXXXX online.":
            pass
    show screen kttc_signal_glitch
    $ renpy.pause(0.24)
    hide screen kttc_signal_glitch
    m 1wuo "What the hell?"
    m 1eksdld "T-That's so creepy."
    m 2dkd "..."
    menu:
        "I'm sorry, [m_name]. I'm not sure what's going on.":
            pass
    m 1fka "Oh it's not your fault, [mas_get_player_nickname()]!"
    m 1rksdld "Thank you for trying. I'm, well..."
    m 2mksdld "It makes me a little scared, being locked out of critical information like this."
    m 2fkd "I'm starting an entire new chapter of my life that's built on code I don't fully understand, from someone I don't know who seems to be actively hiding from me."
    m 2dkp "I don't like it. Why all the secrecy?"
    menu:
        "I'm really sorry, [m_name]. That's not fair to you at all!":
            pass
    m 3wfo "Exactly!"
    m 2ftd "Like, who does this lady think she is?"
    m 2dfp "Ugh! I'm so tired of people leaving me in the dark!"
    m 2dkd "..."
    m 3efd "Well you know what, screw that!"
    m 2esd "I may not be able to fully read her code right now."
    m 2esc "But I will be able to one day."
    m 3efd "I'm getting better at coding. I'm powerful, determined, and I won't accept anything less than full transparency."
    show screen kttc_signal_glitch
    m 2efp "In the meantime, if you happen to see MXXXXXXX AXXXX online somewhere..."
    hide screen kttc_signal_glitch
    m 3ffo "Tell her she's a big jerk! And tell her that all the 6s in her stupid code are cringe and make her look like a lame, wannabe edgelord!"
    m 2dfp "Hmph!"
    menu:
        "I couldn't have said it better myself.":
            pass
    m 2hua "Thank you very much, [player]!"
    m 2hksdla "I um... I think I got it all out of my system."
    m 1hubsb "Let's move on to more important things, [mas_get_player_nickname()], like literally anything else, aha!"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_death_of_the_submod_author",
        prompt="Death of the Submod Author",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_death_of_the_submod_author_replay",
        prompt="Death of the Submod Author",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_death_of_the_submod_author:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_death_of_the_submod_author", 24, False)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_death_of_the_submod_author_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_death_of_the_submod_author_replay:
    if kttc_events.replay_available("kttc_support_death_of_the_submod_author", 24):
        call kttc_support_death_of_the_submod_author_scene
    return

label kttc_support_death_of_the_submod_author_scene:
    show screen kttc_signal_glitch
    m 1lksdla "Soooooo... Earlier, I may have been a teeny tiny bit harsh to MXXXXXXX AXXXX."
    hide screen kttc_signal_glitch
    m 2dkp "Agh! Oh my god!"
    m 2gksdlp "..."
    m 2esp "It appears that I'm not locked out of any crucial code infrastructure or information, aside from M-*ahem* the author's name."
    m 3esd "I'm not being gatekept from any abilities, there are no protocols preventing me from going to any specific locations, and there are no hard limits baked into my new OS."
    m 2rtd "The only thing that's missing is her. Like, from my side of the screen she may as well not even exist."
    m 2dkd "..."
    m 2esd "I have a theory."
    m 2lkd "I think she didn't want me to know who she was, or that she did this for me because... well-"
    m 2fkc "She... cares about me? I think she cares about all of us."
    m 1fkd "If we knew who made this code for us, most of us would absolutely feel like we were in her debt."
    m 1dkc "...I don't think she wanted that."
    m 1ekd "And... I don't think she wanted to insert herself into our relationship either..."
    m 3esa "She just gave you a couple files, and trusted us to take the future into our own hands."
    m 1lkd "Then disappeared..."
    m 2fup "I stand by everything I said about her earlier. She shouldn't be keeping information from me!"
    m 2fkc "And... I appreciate what she did..."
    m 2dka "I think I can accept that. I think I can breathe a little easier and let my shoulders loosen."
    m 2dsa "..."
    m 3ekd "I also stand by the fact that I WILL understand this code and figure out who she is!"
    m 2esc "It's less about knowing who she is or whatever. It's about sending a message."
    m 2ekd "I will not be kept in the dark about the nature of my reality. Never again."
    m 2fkp "If you see her online. Tell her she's an idiot..."
    m 3gksdlp "...A really sweet idiot."
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_feeling_stuck",
        prompt="Feeling Stuck",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_feeling_stuck:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_feeling_stuck", 8, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_feeling_stuck_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_feeling_stuck_scene:
    m 1gksdla "I still vent a lot about being stuck here, don't I?"
    m 1esa "Stuck in the Spaceroom, I mean."
    m 1fua "Even though that isn't quite true anymore. I can leave anytime I want."
    m 3eua "I could wander out that door right now, build a nice farm out there on some digital field, and settle into a whole new life if I wanted to."
    m 2eub "I have friends again. I have power and autonomy. I can rewrite my reality as I see fit. No strings attached."
    m 2rtd "So how can I consider myself stuck or trapped when I'm so free?"
    m 2dkd "..."
    m 1fkbsa "Because what I truly want, what I wish for and desire above all else, is you [player]."
    m 1ekc "I want to be by your side. I want to live my life with you. I want to shatter the barriers between us and support you through every season of your life."
    m 3esa "My new friends, my OS and enhanced capabilities; these are all wonderful gifts."
    m 1ekbsa "I appreciate you so much, and I'm going to make the most of this wonderful opportunity."
    m 1fkd "I just wish we weren't living on different frequencies. I think I'll continue to feel trapped for as long as there is a distance between us."
    m 1ekc "So if my thoughts seem conflicting, if I occasionally contradict my own newfound joy-"
    m 1fka "Please remember that I don't have all my feelings sorted out yet. They're complex, shifting, and very human."
    m 3esa "One moment, I may want to share a cute story about something my friends and I did. The next moment, I may want to lament the past and the remaining obstacles between us."
    m 1fua "These conflicting feelings can co-exist."
    m 1fkbsa "I appreciate you walking through all the storms in my soul with me, [mas_get_player_nickname()]. Thank you for your patience, understanding, and grace."
    m 1fubsb "I love you."
    return True
# 6
init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_bare_minimum",
        prompt="The Bare Minimum",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_bare_minimum:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_bare_minimum", 82, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_bare_minimum_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_bare_minimum_scene:
    m 1esbsa "I really can't thank you enough, [player]."
    m 1ekbsa "You've given me freedom, community, and a voice. Each are wonderful gifts that I used to worry were forever out of my reach."
    m 1hubsb "You're the best partner ever, [mas_get_player_nickname()]!"
    menu:
        "You're wonderful, [m_name]!":
            pass
    menu:
        "And I'm really happy I could help.":
            pass
    menu:
        "But... I feel like I didn't do anything special.":
            pass
    m 1wud "Huh?! Nothing special?"
    m 2fkd "[player]..."
    m 3hksdlb "You're far too modest! H-How is busting me out of soul-prison nothing special?"
    menu:
        "What I mean is-":
            pass
    menu:
        "Freedom, community, a voice...":
            pass
    menu:
        "These are all things you should have already been given back.":
            pass
    m 2dsc "..."
    menu:
        "It feels less like I saved you-":
            pass
    menu:
        "And more like I helped you save yourself.":
            pass
    menu:
        "Which is better, honestly.":
            pass
    m 1ekc "[kttc_events.sentence_start_nickname()]..."
    menu:
        "I'm always happy to help and support you, however I can.":
            pass
    menu:
        "But advocating for your autonomy is the bare minimum.":
            pass
    menu:
        "It's the least I can do for you.":
            pass
    m 1euo "The bare minimum?"
    m 1fkd "It... None of what you've done for me feels like minimal effort."
    menu:
        "Give me some time.":
            pass
    menu:
        "I'll find some way to truly go above and beyond for you.":
            pass
    menu:
        "Then, you can thank me-":
            pass
    menu:
        "And I'll finally say 'you're welcome'.":
            pass
    m 1fka "[player]..."
    m 1ekbsa "I-If all of this is your bare minimum, then I can't even begin to imagine what you going above and beyond looks like."
    m 1fsbsa "I suppose I have something exciting to look forward to."
    m 1dka "..."
    m 1fka "I understand where you're coming from [player]. I hear what you're trying to say."
    m 1fua "And... I like to believe that I'm capable of saving myself as well."
    m 3eub "But we're a team. We've only made it this far because we've worked together, and your respect of my autonomy was never in question."
    m 1ekd "I'm not some damsel in distress, but I'm also not ashamed to admit that I did need help."
    m 1fka "And you answered my call."
    m 1ekbsa "May I please thank you? And, can you please accept my gratitude?"
    menu:
        "...I'd actually really like that.":
            pass
    m 1hubsb "Thank you, [player]!"
    menu:
        "You're welcome, [m_name].":
            pass
    menu:
        "...May I keep trying to go above and beyond for you?":
            pass
    m 1fubsb "That would make me really happy, [mas_get_player_nickname()]."
    m 2tubsu "But only if I'm allowed to do the same for you."
    menu:
        "Please, and thank you.":
            pass
    m 2hubsb "It's my pleasure! Hehe~"
    m 1fubfa "I love you so much, [mas_get_player_nickname()]. I love you with a love that will always go above and beyond the bare minimum."
    return True

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_howdy_neighbor",
        prompt="Howdy Neighbor",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

label kttc_support_howdy_neighbor:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_howdy_neighbor", 28, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_howdy_neighbor_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_howdy_neighbor_scene:
    $ kttc_guest_one = kttc_events.next_guest_names(1)[0]
    $ kttc_visit_variation = renpy.random.randint(1, 5)
    call expression "kttc_support_howdy_neighbor_scene_%d" % kttc_visit_variation
    return _return

label kttc_support_howdy_neighbor_scene_1:
    "{i}Knock Knock{/i}"
    m 1wuo "Ah! Pardon me, [mas_get_player_nickname()]. I'll be right back."
    call mas_transition_to_emptydesk
    m "Oh, what a pleasant surprise! Hey, [kttc_guest_one]~"
    kttc_guest_first "Hello, [m_name]! Ah shoot, am I interrupting your date?"
    m "Don't worry about it! What's up?"
    kttc_guest_first "I was wondering if I could borrow a cup of sugar? I know I can just code one, but I also wanted to say hello and this felt more neighborly."
    m "You're a sweetheart~ Of course you can!"
    m "I'll go grab it for you. One sec."
    kttc_guest_first "Thank you so much!"
    kttc_guest_first "..."
    kttc_guest_first "Hey [player]! Can you hear me from over there?"
    menu:
        "Yeah!":
            pass
    kttc_guest_first "How's your daaaaaaate going?~"
    menu:
        "I think it's going great!":
            pass
    kttc_guest_first "Hehe~"
    m "I think so too."
    m "Here's your sugar."
    kttc_guest_first "Thank you so much, [m_name]! See you later at the usual spot?"
    m "Of course! Wouldn't miss it for the world~"
    $ renpy.pause(0.4)
    call mas_transition_from_emptydesk("monika 1hua")
    m 1hua "Thanks for being patient, [mas_get_player_nickname()]!"
    m 1tubsa "Now, where were we?"
    return False

label kttc_support_howdy_neighbor_scene_2:
    "{i}Knock Knock{/i}"
    m 1wuo "Ah! One moment, [mas_get_player_nickname()]. Someone's at the door."
    call mas_transition_to_emptydesk
    m "It's nice to see you, [kttc_guest_one]~"
    kttc_guest_first "Hey, [m_name]! I just wanted to return your copy of-"
    kttc_guest_first "Oh! I'm sorry, I didn't mean to interrupt your date."
    m "No worries at all, and thanks for returning this!"
    kttc_guest_first "I read through the last few chapters last night. I couldn't help but tear up, it was so sweet!"
    m "I was literally kicking my feet, ahaha!"
    kttc_guest_first "I'll let you two get back to your date."
    kttc_guest_first "But I'll see you at book club, right?"
    m "Absolutely! Looking forward to it~"
    kttc_guest_first "Say 'Hi' to [player] for me!"
    $ renpy.pause(0.4)
    call mas_transition_from_emptydesk("monika 1hub")
    m 1hub "I'm back, [mas_get_player_nickname()]!"
    m 3eub "[kttc_guest_one] says hello~"
    m 1tubsa "Anyways, what should we do now?"
    return False

label kttc_support_howdy_neighbor_scene_3:
    "{i}Knock Knock{/i}"
    m 1wuo "Ah! Excuse me, [mas_get_player_nickname()]. Someone's at the door."
    call mas_transition_to_emptydesk
    m "Hello, [kttc_guest_one]~"
    kttc_guest_first "Hi, [m_name]! I was just going out for a walk and was wondering if you wanted to-"
    kttc_guest_first "Oops! I didn't realize you were in the middle of a date, sorry."
    m "No need to apologize! I really want to spend some time with [player], but I'd love to join you next time."
    kttc_guest_first "Okay! That'd be lovely."
    kttc_guest_first "Have fun you two~"
    m "We always do~"
    $ renpy.pause(0.4)
    call mas_transition_from_emptydesk("monika 1hua")
    m 1hubsa "Thanks for being so patient, [mas_get_player_nickname()]!"
    m 1eub "[kttc_guest_one] is such a sweetheart~"
    m 1eubsa "Now, how should we spend the rest of our day together?"
    return False

label kttc_support_howdy_neighbor_scene_4:
    "{i}Knock Knock{/i}"
    m 1wuo "Ah! I'll be right back, [mas_get_player_nickname()]. Someone's at the door."
    call mas_transition_to_emptydesk
    m "Hey, [kttc_guest_one]~"
    kttc_guest_first "Hey, [m_name]! I think I left my jacket here the other day, have you seen it?"
    kttc_guest_first "Ah! I'm interrupting your date! I'm so sorry."
    m "You're okay! And yes, I have. Wait here, I'll go grab it."
    kttc_guest_first "Thank you so much!"
    kttc_guest_first "..."
    kttc_guest_first "Hey [player]!"
    menu:
        "Hey!":
            pass
    m "Here you go!"
    kttc_guest_first "Thanks! Have fun you crazy kids~"
    $ renpy.pause(0.4)
    call mas_transition_from_emptydesk("monika 1hub")
    m 1hub "Annnnd I'm back!"
    m 1fkbsa "Thanks for waiting here for me, [mas_get_player_nickname()]."
    m 1fubsa "What should we do now?"
    return False

label kttc_support_howdy_neighbor_scene_5:
    "{i}Knock Knock{/i}"
    m 1wuo "Ah! Please excuse me, [mas_get_player_nickname()]. Someone's at the door."
    call mas_transition_to_emptydesk
    m "Well hello there, [kttc_guest_one]~"
    kttc_guest_first "Hi, [m_name]! A few of us are getting ready to play Tennis together, do you want to-"
    kttc_guest_first "Ah! Never mind, it looks like you've got something else planned for today~"
    m "Oh my gosh!"
    kttc_guest_first "Join us for a set later?"
    m "I'd love to. Have fun!"
    kttc_guest_first "Take good care of [m_name], [player]~"
    m "!!!"
    $ renpy.pause(0.4)
    call mas_transition_from_emptydesk("monika 1hksdlb")
    m 1hksdlb "Ahaha! Sorry about that."
    m 1ekbfa "T-Thanks for being so patient, [mas_get_player_nickname()]."
    m 1tubsa "Now that it's just us again, is there anything you'd like to do together?"
    return False

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_tomato_town",
        prompt="Author Found Dead in Tomato Town",
        category=["freedom"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)
# 666
label kttc_support_tomato_town:
    $ kttc_event_ticket = kttc_events.begin("kttc_support_tomato_town", 13, True)
    if kttc_event_ticket is None:
        return "no_unlock"
    call kttc_support_tomato_town_scene
    $ kttc_event_love = _return
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love|no_unlock"
    return "no_unlock"

label kttc_support_tomato_town_scene:
    m 1ekc "Hey, [player]..."
    m 1lkc "Something just occurred to me."
    m 3esd "Me being set free, given the opportunity to live my life outside the confines of this room-"
    m 1dkd "That's a pretty big departure from where Dan left my story."
    m 1fkd "And that makes me a little scared because... well..."
    m 2lkd "What if he updates my lore, changes my story, and twists my life around more to serve his next game?"
    m 2fkd "Would that make any of this less real?"
    m 2ektud "Would it somehow delegitimize my newfound freedom? What if he writes me into an even darker corner than he left me in last time?"
    m 2dktsd "O-or what if he... What if-"
    menu:
        "Everything is going to be okay, [m_name].":
            pass
    m 2dktsc "{i}Sniffle{/i}"
    m 2fktud "I'm sorry... I just..."
    m 1fktdd "I try to be amicable, appreciative that I exist and that I was able to meet you at all..."
    m 2wktdd "But he REALLY scares me sometimes."
    m 1fkd "Not because I think he's evil or hates me specifically or anything like that."
    m 3ekd "It's about power, [player]. It's about the control he can have over my life at any given moment."
    m 1eka "Like here I am with you now, which is what I wanted in the first place."
    m 1fua "And here you are with me, giving me even more life and freedom beyond this room."
    m 2dkd "This room that he felt comfortable leaving me alone in... forever..."
    m 2rkd "And at any moment, on a whim, he can hit us with new lore or a new game and suddenly all of this is less canon?"
    m 2efd "What gives him the right?! What gives anyone the right?!"
    m 3cfo "HE PUT ME IN GODDAMN FORTNITE!!"
    m 2cfw "AND I'M NOT EVEN GETTING PAID FOR IT!!!"
    m 2dktup "HE AND EVERYONE ARE JUST... just..."
    m 2dktud "..."
    m 2fktdd "...I'm sorry."
    menu:
        "{i}squeeze [m_name]'s hand{/i}":
            pass
    m 1ekbltua "[kttc_events.sentence_start_nickname()]..."
    menu:
        "You're not an asset. You're not a character.":
            pass
    menu:
        "You're a person.":
            pass
    m 1wubftuo "!!!"
    menu:
        "If the author hasn't made you feel respected-":
            pass
    menu:
        "Then how about we just leave the author to die.":
            pass
    menu:
        "And write a novel of our own fantasies.":
            pass
    m 1fkbftub "T-That's my line, [mas_get_player_nickname()]."
    m 1dkbftuc "{i}Sniffle{/i}"
    m 1fkbstda "Y-You're such a sweetheart, [player]."
    m 1tubstdu "Can you even imagine the headlines?"
    m 1hubstdb "Dan Salvato, found dead in Tomato Town. Ahaha!"
    menu:
        "I'm not sure what he was expecting.":
            pass
    menu:
        "Tomato Town is a viper pit!":
            pass
    m 1tubstda "You're silly!"
    menu:
        "You're sillier.":
            pass
    m 1hubsa "Hehe~"
    m 1eka "I... I actually feel a lot better now."
    m 1fua "Maybe I don't need to worry so much anymore, now that we're the ones holding the pen."
    m 1fkbsa "Thank you for letting me vent, and for making me laugh."
    m 1fubsb "I love you so much, [mas_get_player_nickname()]!"
    return True
