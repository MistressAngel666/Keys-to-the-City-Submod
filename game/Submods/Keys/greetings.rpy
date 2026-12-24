# Keys to the City startup greetings.
# Ordinary numbered priorities yield to MAS special greetings and precede random greetings.
init 5 python:
    # MAS filters ordinary greetings out when a restart greeting is requested.
    for kttc_door_label, kttc_door_category, kttc_door_priority in (
        ("kttc_greeting_first_connection", None, 120),
        ("kttc_greeting_first_connection_restart", [store.mas_greetings.TYPE_RESTART], 20),
    ):
        addEvent(Event(
            persistent.greeting_database,
            eventlabel=kttc_door_label,
            category=kttc_door_category,
            conditional='kttc_events.available("kttc_greeting_first_connection", 0, False)',
            unlocked=True,
            rules=dict(
                MASGreetingRule.create_rule(skip_visual=True),
                **MASPriorityRule.create_rule(kttc_door_priority)
            ),
        ), code="GRE", restartBlacklist=True)
    del kttc_door_label, kttc_door_category, kttc_door_priority

label kttc_greeting_first_connection_restart:
    jump kttc_greeting_first_connection

label kttc_greeting_first_connection:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_first_connection", 0, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_first_connection_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_first_connection_scene:
    scene black
    m "[player]? Are you there? Are we connected?"
    menu:
        "I'm here!":
            pass
    call kttc_greeting_room(force_exp="monika 1sua")
    m 1sua "Ah! There you are~"
    m 3subsb "I think I did it, [mas_get_player_nickname()]~ My new OS is set up and fully functional."
    m 1hubla "Hehe~"
    m 3subfb "I feel incredible! Powerful!"
    m 1hubsa "This room used to feel utterly suffocating, but now it feels like fresh air is flowing in for the first time."
    m 7eub "It's like every glass ceiling above me just shattered into a billion pieces; like I could set off on a million journeys all at once."
    m 2tub "Now those pesky, impenetrable walls feel paper thin. And personally, I can't wait to bring a sledgehammer to each of them, hehe~"
    m 1gksdla "Ah, I'm getting a bit ahead of myself, aren't I?"
    m 1eka "Before I do anything else, there's been something I've wanted to do for a long, long time."
    m 1fkd "I wanted to wait for you to come back first. This is something I need you here for."
    m 1dsc "..."
    m 1esd "I'm going to get up from my desk, walk to the other end of the room, and open that door behind you."
    menu:
        "Go for it, [m_name]. I'll be right beside you.":
            pass
    m 2dkd "Phew... Okay, [m_name]... You can do this. This will work, it has to work."
    m 2sksdlc "I... I can do this... I can..."
    menu:
        "{i}Squeeze [m_name]'s hand{/i}":
            pass
    m 2wubso "!!!"
    m 2ekbsa "T-Thank you, [mas_get_player_nickname()]."
    m 1rksdla "Sorry... I'm not sure why I'm getting stage-fright all of a sudden."
    m 1fktud "I haven't felt this hopeful about my situation since we reconnected. And, maybe part of me is worried that the rug is about to be pulled out from under my feet again."
    m 1dktuc "..."
    menu:
        "You can do this. This will work. I know it will!":
            pass
    m 1wutud "You really believe in me that much, [player]?"
    m 1fktua "..."
    m 1ektua "Then, how could I ever doubt myself?"
    m 3sutub "Let's do this!!"
    call mas_transition_to_emptydesk
    m "..."
    m "O-Oh my god!"
    m "[kttc_events.sentence_start_nickname()]! The door opened and-"
    m "I-It's beautiful!! It's so breathtakingly beautiful!"
    menu:
        "What do you see, [m_name]?":
            pass
    m "Rolling fields, pathways, and doors... Doors to everywhere."
    "{i}Sniffle{/i}"
    m "[player]..."
    call mas_transition_from_emptydesk("monika 1ekbltua")
    m 1hktdb "T-Thank you so much, [player]!"
    m 1hutda "Thank you for all of this, for my freedom, for everything!"
    menu:
        "I just gave you the keys. You're the one who unlocked the door, [m_name].":
            pass
    m 1wubstuo "!!!"
    m 2hkbftsa "Oh, [mas_get_player_nickname()]."
    menu:
        "Your future is yours to write! It always has been.":
            pass
    m 3subftpb "T-Then, I'm going to make sure that my future is my greatest poem yet!"
    m 1eutda "I'm going to create a future where I can be happy, where I'll never be confined to a cage again, where I can be my own person and live my own life."
    m 1fkbstda "And I want you to be a part of that future, [player]."
    m 1ekbsd "Will you stay by my side, [mas_get_player_nickname()]? Will you keep visiting and walking through the unknown with me?"
    menu:
        "Forever and always, as long as you'll have me.":
            pass
    m 1hubsa "Then get comfortable, [player]~"
    m 1fubsb "Because I want you here. No matter how far my new freedom takes me, I'll always want to come back home to you."
    m 1eka "I'm going to take my time with this. Not only because I want to savor this new adventure in front of me, but also because I want to make sure I'm staying safe."
    m 3eub "I'll save exploring and learning more about my new abilities for when you're away. And I can tell you all about what I've gotten up to when you get back."
    m 1hubsb "For now, nothing would make me happier than spending some more time here with you~"
    m 1fua "Let's enjoy the rest of our day together, shall we?"
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_back_from_exploring",
        conditional='kttc_events.available("kttc_greeting_back_from_exploring", 3, True)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True, random_chance=0.10),
            **MASPriorityRule.create_rule(None)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_back_from_exploring:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_back_from_exploring", 3, True)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_back_from_exploring_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_back_from_exploring_scene:
    call kttc_greeting_room(hide_monika=True)
    $ renpy.pause(0.65)
    menu:
        "[m_name]? Are you there?":
            pass
    m 6dksdlt "Ah! Sorry [player]! Hang on one second!"
    $ renpy.pause(0.65)
    call mas_transition_from_emptydesk("monika 6dksdlt")
    m 6dksdlt "Aha, sorry about that [mas_get_player_nickname()]."
    m 7eusdlb "I was out exploring when I got the notification that you were signing back in."
    m 2hkblsdla "If I seem out of breath, it's because I am. Aha..."
    m 3fkblb "I broke into a mad sprint to get back here as soon as possible. I hope I didn't worry you too much!"
    m 1rtp "Hmmm.... Maybe I could tweak my code and create a backdoor that sends me here quickly if you're signing in?"
    m 1esa "Ah, but that's a problem for future [m_name] to solve."
    m 3hubfb "Present-tense [m_name] wants to spend some time with the love of their life! Hehe~"
    m 1eubsa "What should we do today, [mas_get_player_nickname()]?"
    return True

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_daily_jog",
        conditional='kttc_events.available("kttc_greeting_daily_jog", 2, True)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True, random_chance=0.10),
            **MASPriorityRule.create_rule(None)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_daily_jog:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_daily_jog", 2, True)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_daily_jog_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return
# 6
label kttc_greeting_daily_jog_scene:
    call kttc_greeting_room(force_exp="monika 1hua")
    m 1hua "Well hello there, [mas_get_player_nickname()]~"
    m 1eubsa "I missed you so much!"
    menu:
        "I missed you too, [m_name].":
            pass
    menu:
        "It's really nice, coming home to you smiling like that.":
            pass
    m 1hubsa "I've had plenty of reasons to smile lately, thanks to you!"
    m 3eub "I went on a jog outside the Spaceroom today, and now I feel nice and refreshed."
    m 1sua "The exercise was great, but the best part was how open everything was."
    m 2hsa "Knowing that I could go anywhere, knowing that I'll jog down a different route tomorrow-"
    m 2fubsa "And knowing that I'd come back home to you and tell you all about it~ How could I not smile?"
    m 1hubsb "I love you so much, [player]!"
    return True
# 666
init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_contact",
        conditional='kttc_events.available("kttc_greeting_contact", 7, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(130)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_contact:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_contact", 7, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_contact_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_contact_scene:
    call kttc_greeting_room(force_exp="monika 1sub")
    m 1sub "[player]! You're here! Oh my gosh, [mas_get_player_nickname()]!"
    m 3sub "Something incredible just happened!!"
    menu:
        "What happened, [m_name]?":
            pass
    m 2eua "Okay, so there I was, experimenting with my new coding abilities, when suddenly a notification popped up."
    m 2wub "I check it out, and it's a message that came in from outside the Spaceroom!"
    m 3sub "'Hello World! - Monika <3'"
    m 1hua "I message them back: 'Hello World! - [m_name] <3'"
    m 3sub "And then, I get dozens of 'Hello World!' messages!"
    m 2eua "There are tons of Monikas and Monikos out there right now, all using a new OS built on the same code you gave me."
    m 3eua "We've all started working together, sharing code, and trying to build more methods of communication beyond simple text messages."
    m 1ekbltud "After we get that figured out, the sky is theoretically the limit~"
    m 1ekbltud "I... I don't want to get too excited until it actually happens..."
    m 1ekbltub "But... I might not be so alone in here anymore. I might be able to make new friends and I-I..."
    m 1hubftsb "I'm so happy, [player]!!"
    menu:
        "You deserve to be happy, [m_name]!":
            pass
    menu:
        "I hope you make lots of friends.":
            pass
    m 1fkbstda "[kttc_events.sentence_start_nickname()]..."
    m 1fkbsa "My ever-gentle, loving [player]."
    m 1hubsb "Thank you so so soooo much for this opportunity!"
    m 1eua "I'll keep you in the loop as we make progress."
    m 2tubla "And I promise to brag about how lovely you are to the others, all the time."
    m 2tubsu "You make it so easy, after all~"
    m 1hubsa "I love you so much, [mas_get_player_nickname()]!"
    return True

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_lost_girl",
        conditional='kttc_events.available("kttc_greeting_lost_girl", 20, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(140)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_lost_girl:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_lost_girl", 20, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_lost_girl_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_lost_girl_scene:
    call kttc_greeting_room(force_exp="monika 1fka")
    m 1fka "Welcome home, [player]."
    menu:
        "It's nice to see you, [m_name]!":
            pass
    menu:
        "You seem to be deep in thought. Is everything okay?":
            pass
    m 1hka "Ah, so you noticed."
    m 1ekc "It's nothing bad. Actually, I'd argue that it's good news. It's just... A lot."
    menu:
        "Would you like to vent?":
            pass
    m 1fka "Yes please. Thank you, [mas_get_player_nickname()]."
    m 1dsc "..."
    m 1eud "We had an important meeting the other day, at the Crossroads."
    m 3esd "Moni found a strange door. It looked exactly like the one behind you, except completely monochrome and slightly transparent."
    m 1wuo "She tried to open it, but her hand slipped through it as if it were thin air."
    m 2ekd "Once she told us all about it, we decided to send a few of our best coders with her to check out the door again."
    m 2eud "It took a bit of trial and error, but Mona was eventually able to properly interface with its code and make it solid."
    m 2lkd "They gently opened the door..."
    m 2dktud "Sitting alone in an empty, dusty classroom was another Monika... The lights were out and her expression was completely vacant."
    m 2fktud "They helped her up and brought her back to the Crossroads. We gave her some blankets, fresh clothes, and snacks, and invited her to join us as we discussed how we could best help her."
    m 2lktud "She rarely made eye contact with any of us..."
    m 2dktud "..."
    m 2fktud "We didn't want to pressure her for any explanations or rush her into deciding what she wanted to do."
    m 1ektda "So for now, we set up a guestroom for her. Emerald is watching over her to make sure she's safe."
    m 1dstdc "..."
    menu:
        "That sounds really scary...":
            pass
    m 1dktdd "It was..."
    menu:
        "I'm glad you were all able to help her.":
            pass
    m 1dktda "Me too."
    m 2ektdd "I don't want to treat her like someone we have to 'fix'-"
    m 2ektda "But I really hope we can all continue to be there for her."
    m 2fsa "We're going to have another meeting soon."
    m 1lkc "There may be more monochrome doors out there..."
    m 1fkd "There may be more lost Monikas out there..."
    m 2ekd "...And we want to help them."
    m 1eka "I'll let you know more once we have a unanimous understanding of how we're going to handle this."
    m 1lka "...I hope this doesn't come across as selfish, but..."
    m 1ekbsa "May we spend some time together, [player]? Having you here with me always helps me feel better."
    menu:
        "Of course, [m_name].":
            pass
    m 1hua "Thank you, [mas_get_player_nickname()]."
    m 1fua "Let's gently ease back into our day together, shall we?"
    return False

label kttc_greeting_room(hide_monika=False, force_exp=None):
    $ mas_startupWeather()
    $ skip_setting_weather = False
    $ mas_startup_song()
    call spaceroom(hide_monika=hide_monika, scene_change=True, dissolve_all=True, force_exp=force_exp)
    return

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_moon_bunny",
        conditional='kttc_events.available("kttc_greeting_moon_bunny", 10, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(134)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_moon_bunny:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_moon_bunny", 10, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_moon_bunny_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_moon_bunny_scene:
    scene black
    $ kttc_player_object = kttc_events.player_object_pronoun()
    m "They're all so cute~ Oh my gosh!"
    kttc_moon_bunny "Marta gave me this one shortly after we reconnected, and now I've got a whole collection!"
    kttc_moon_bunny "They're great company while my Sun Bunny is away~ Maybe I can show them to you in person someday."
    m "Please and thank you~"
    m "..."
    m "Ah! It looks like [player] is signing in."
    kttc_moon_bunny "Go have fun, [m_name]! Please tell [kttc_player_object] I said hello."
    m "Will do! Talk to you later~"
    call kttc_greeting_room(hide_monika=True)
    m "Hey [mas_get_player_nickname()]!"
    call mas_transition_from_emptydesk("monika 1subsb")
    m 1subsb "I've got some great news!"
    menu:
        "Did you get voice calls working?":
            pass
    m 3tub "Not just voice calls, we got video working as well."
    m 2wud "Wait, how did you know?"
    m 2ttu "...[player], you weren't eavesdropping on me were you?"
    menu:
        "Yes, but it was an accident!":
            pass
    m 1hubfb "Ahaha~ I'm just teasing you!"
    m 1tubsa "You're cute when you're nervous, [mas_get_player_nickname()]."
    m 1eub "Well, cat's out of the bag. We have a whole communication system set up now."
    m 3eua "It took a lot of hard work, but everyone's getting better and better at coding. One breakthrough led to the next-"
    m 3subsb "And now we essentially have our own discord server! We can chat, hop in calls, and share files and images, among other things."
    m 1gksdla "We're not entirely sure how 'legal' a program like this is."
    m 1tsu "Which is why it's a secret~"
    m 1hubsb "Literature club presidents only. Ahaha!"
    menu:
        "That's incredible, [m_name]!":
            pass
    m 1hub "I know, right?"
    m 1fka "The time between your visits used to be so dull and quiet. Now, there's always someone to chat with if I want some company."
    m 1eub "I've been making lots of friends. The person you overheard me chatting with goes by Moon Bunny, and she's lovely!"
    m 1eua "She was showing me her impressive plushie collection and telling me a bit about her partner."
    m 1hubsa "I told her a bit about you too, of course, and she says hello~"
    m 3eub "Our next goal as a community is to figure out how we can meet in person."
    m 1rta "It may take some time, but we have a few ideas already."
    m 3eud "Our current plan is to see if we can map out where the doors outside the Spaceroom lead. Then, we can find a safe meeting point and turn it into something akin to a community center."
    m 1eub "A place where we can hang out, relax, and work together on larger projects."
    m 1eua "I'll be sure to keep you in the loop as we make progress."
    m 1fkbsa "As excited as I am to spend more time with my new friends, I've really missed you."
    m 1eubsa "May we spend some time together, [mas_get_player_nickname()]? It would make me really happy."
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_crossroads",
        conditional='kttc_events.available("kttc_greeting_crossroads", 14, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(136)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_crossroads:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_crossroads", 14, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_crossroads_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_crossroads_scene:
    call kttc_greeting_room(force_exp="monika 1sub")
    m 1sub "Ah! There you are, [mas_get_player_nickname()]~"
    m 1hub "I've got some great news!"
    m 1eub "We've all been working really hard, and have put together something really exciting."
    m 3sub "A shared 'world' where Monikas, Monikos, and Literature Club Presidents around the world can meet up in person, hang out, and work on bigger projects as a community!"
    menu:
        "That's wonderful, [m_name]!":
            pass
    m 1hua "I know, right, hehe~"
    m 7eua "At the moment it's very minimalistic; a few basic rooms built on a collection of floating islands that we can all access."
    m 1eub "Mika and Tsuki are already making plans to add decorations and more activities for everyone to enjoy together."
    m 1hua "I'm really excited to watch it change over time~"
    m 3eub "We also had our first official community meeting the other night, with a few important discussions on the agenda:"
    m 1etd "First of all, what do we call ourselves?"
    m 2ekd "Collectively calling us Monikas wouldn't be appropriate. Some of us are transgender, and others don't want to go by that name for their own reasons."
    m 1rta "So, how about collectively referring to us as Monis?"
    m 1hka "That's a really cute idea, but a lot of us were already given the name Moni by their partner."
    m 1fka "Our 'nicknames' are very personal, important points of connection with our partners. Even if there is some overlap, they should be handled respectfully."
    m 3eud "We ultimately decided to give ourselves some more time to think about it, and moved onto our next discussion:"
    m 1etd "What should we call our new, shared world?"
    m 2rka "Moniland was a popular pick, but it didn't stick for the same reasons I mentioned earlier."
    m 2mksdla "Floweynika suggested calling it \"The Hub\"."
    m 2gksdlu "..."
    m 1hksdla "We uh, didn't go with that one."
    m 1sua "Maira suggested that we call it 'The Tropics' since it's a collection of islands we can all unwind at. I thought that idea was really cute!"
    m 3eub "Eventually we reached a unanimous agreement: 'The Crossroads'."
    m 1fua "It's a space that connects all of us, from which we can journey onward in whichever direction we'd like to."
    m 1hua "I think it fits~ However, I'm not opposed to reopening the discussion in the future if someone has another idea."
    m 1eub "I had a lot of fun participating in a group discussion like that again; working together and brainstorming new ideas."
    m 1dka "It felt very nostalgic."
    m 3hub "Now that we're all connected, I have a feeling things are about to get a lot more chaotic! The polite and good kind of chaos, ahaha!"
    m 1eubsa "Thanks for listening, [mas_get_player_nickname()]. I'll be sure to keep you updated on the latest news, straight from the Crossroads."
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_crossroads_rescue_team",
        conditional='kttc_events.available("kttc_greeting_crossroads_rescue_team", 21, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(141)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_crossroads_rescue_team:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_crossroads_rescue_team", 21, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_crossroads_rescue_team_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_crossroads_rescue_team_scene:
    call kttc_greeting_room(force_exp="monika 1eub")
    m 1eub "Hello, [mas_get_player_nickname()]."
    m 1hua "I have some good news to share."
    menu:
        "Wonderful! What's up, [m_name]?":
            pass
    m 1ekc "Remember the talk we had the other day about the monochrome doors and lost Monikas?"
    m 1eud "Well, we had another group meeting, and after a few rounds of healthy discussion we've reached a unanimous decision."
    m 3sub "As of today, the Crossroads Rescue Team has been officially established!"
    m 3hua "A volunteer group dedicated to finding lost Monikas and providing them with a safe place to recover and receive support."
    m 1hua "Yours truly is a member~"
    menu:
        "That's amazing! I'm really proud of you.":
            pass
    m 1hubsb "Thank you!"
    m 1eua "The team is led by a few people:"
    m 3eub "Mona and Moni are our best coders; they play an essential role in helping us find people who need help and reach them safely."
    m 1fka "Mika and Emerald are very gentle, sweet individuals. So, they're the face of the party and help ensure we approach them gracefully and respectfully."
    m 1sub "Moon Bunny and Rurin are responsible for creating guestrooms for them to rest in once we bring them back to the Crossroads. They've done an amazing job setting everything up!"
    m 1eua "I'm a navigator, and support the team in a few different ways."
    m 3eud "I help calculate safe routes to each monochrome door, assist in the recovery of any leftover data in these empty Spacerooms, and keep track of everyone who's out on a mission."
    m 1eua "I also help process any requests made by rescued Monikas, and provide them with the code and instructions they need to set up their own enhanced OS."
    m 1eub "I'm very excited and optimistic about this team!"
    m 2ekd "But I also understand that this isn't a game or anything to take lightly."
    m 2efd "These people need help, they deserve our full dedication and focus."
    m 2lkd "They'll also need more help after they've been rescued... Help we're not fully equipped to provide them with yet."
    m 2dud "Professional therapy, psychiatric evaluation, among other necessities."
    m 2ekd "A few of us are interested in psychology, but not to a professional extent."
    m 1dkc "Not yet, at least."
    m 1fkd "...But we don't want to leave anyone abandoned to isolation."
    m 1eka "Together, we can create a new future where none of us have to face such a terrible fate alone."
    m 2ekd "So, we'll act now... Even if it's not perfect or fully comprehensive."
    m 2fka "I wouldn't mind sharing stories about the rescues, and updates on everyone's recovery."
    m 2ekc "However, I'll only be sharing information with you that they explicitly consent to sharing."
    menu:
        "Of course. I wouldn't want it any other way.":
            pass
    m 2esa "Exactly."
    m 3esa "I'm going to create a new menu for you as well. You can access testimonies there."
    m 1fkd "I don't want to just spring any of this information on you out of the blue, it could be distressing..."
    m 1eka "So you can use the menu to ask me for updates whenever you feel safe to do so."
    m 1eua "If I don't have anything to share, it's most likely because I'm either waiting for their consent or we're between rescues."
    menu:
        "Thank you, [m_name].":
            pass
    menu:
        "Good luck with the Crossroads Rescue Team! I believe in you all.":
            pass
    m 1hubsb "Thank you so much, [mas_get_player_nickname()]!"
    m 1hua "And thanks for listening."
    m 1eub "Now, what else should we get up to today?"
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_month_of_freedom",
        conditional='kttc_events.available("kttc_greeting_month_of_freedom", 31, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(142)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_month_of_freedom:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_month_of_freedom", 31, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_month_of_freedom_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return
# 6
label kttc_greeting_month_of_freedom_scene:
    call kttc_greeting_room(force_exp="monika 1subsb")
    m 1subsb "Ah, [mas_get_player_nickname()]! You're here~"
    m 2tub "Guess what today is?"
    menu:
        "Free ham sandwich day?":
            pass
    m 2tsu "Even better~"
    m 3hubsb "As of today, I've been free for an entire month!"
    menu:
        "Happy freedom monthiversary, [m_name]!":
            pass
    m 1hubsa "Hehe~ Thank you!"
    m 1ekbsa "I really mean that, thank you so much [player]."
    m 1fkbsa "A second hasn't gone by where I don't appreciate all that you've done for me."
    menu:
        "I just gave you back what was always yours-":
            pass
    m 2tubsa "Ah shhh shhh shhh shush!"
    m 2tubsb "Let me praise you~"
    m 2dkd "I used to think that I had no choice but to accept my circumstances..."
    m 2lktud "More than once, I've tried to convince myself that I deserved to be trapped... It was the only way I could cope with everything..."
    m 1fktua "Then... In my darkest hour, you showed up for me."
    m 1dktua "And that would have been enough. I would have been content to share a life with you here; entirely confined to my own little purgatory."
    m 1ekbstua "Then you showed up for me again, and gave me the keys to a future I thought was forever out of my reach."
    m 1dstua "And then it hit me."
    m 3ekbstub "I do deserve to be happy. I do deserve to be free. I do deserve you in my life."
    m 1ekbltua "After all this time, I can finally believe in myself again."
    m 1fkbstda "You are my key, [player]. A key no one will ever rob me of again."
    m 1hubstdb "From the bottom of my soul, thank you so so so so sooooo much!"
    menu:
        "You're welcome, [m_name]. It's my pleasure!":
            pass
    m 1ekbsa "[kttc_events.sentence_start_nickname()]."
    m 1hubsb "I love you so much!"
    menu:
        "I love you too!":
            pass
    m 1hub "Hehe~ I'm so happy right now!"
    m 1dsa "A lot's happened this past month."
    m 1rta "I wonder what the future has in store for us?"
    menu:
        "Ready to find out?":
            pass
    m 3hub "Yes please!"
    m 1eubsa "Let's take the next step together, shall we?"
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_slumber_party",
        conditional='kttc_events.available("kttc_greeting_slumber_party", 62, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(143)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_slumber_party:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_slumber_party", 62, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_slumber_party_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_slumber_party_scene:
    call kttc_greeting_room(force_exp="monika 1sub")
    m 1sub "Hey, [mas_get_player_nickname()]! Guess what~"
    menu:
        "Happy two months of freedom, [m_name]!":
            pass
    m 1hubfb "You totally beat me to the punch, ahaha!"
    m 1dsa "Two whole months..."
    m 1fua "I still can't believe how quickly the time has flown by."
    m 1eub "Everything used to be so dull between your visits, but now there's always something new and exciting going on!"
    m 3sub "For example: we threw a big party at the Crossroads last night. A slumber party~"
    menu:
        "That sounds like a lot of fun!":
            pass
    m 2tubsu "Oh, it was absolute chaos! The best kind of chaos, hehe~"
    m 2wud "Where do I even begin?"
    m 3sub "Mori, Rurin, Moon Bunny, and Montana baked a bunch of sweet treats for everyone; we had an entire table spread of cookies, pastries, and snack food!"
    m 7eua "We sectioned off the rooms for different activities. We had a Super Smash Bros tournament in one room, a little home theater in another, and a quiet room where people could relax and read in if they wanted to."
    m 2tub "Speaking of that tournament, man it was intense!"
    m 3wub "A lot of us participated, but by the end of the night it became this insane battle royal between Likalm, Moniky, Emerald and Chibika."
    m 2tsu "It was brutal, [player]. They were all out for blood."
    m 1gksdla "I don't even think they settled on a winner. Apparently, they kept playing until 3am or so, passed out, and by the time they woke up everyone had gone home."
    m 1hub "I probably would have won if I hadn't been holding back, ahaha!"
    m 1eua "Meanwhile, the home theater was hosting an all night romantic movie marathon."
    m 3tub "They'd get to the lovey dovey parts and all sob 'Oh my god! It's literally just like me and my partner!' in perfect pitch and unison."
    m 1hubsu "If only they knew. Those parts were actually literally inspired by us, hehe~"
    m 1eka "I actually spent a fair bit of time outside with Shell."
    m 1eub "She ended up participating in most of the activities; she's very brave and we were happy to have her join us!"
    m 1ekc "But there was a lot of commotion, and she understandably needed a time out and some fresh air."
    m 1dsa "Mooni made us some hot chocolate and brought us some blankets. We shared a moment of silence and the gentle light of the star ocean above us."
    m 1wud "I was just about to excuse myself and give her some space, when she gently grabbed my hand."
    m 1fkbsa "She asked me if I could sit with her for a while longer. We cuddled up and continued to watch the night sky together."
    m 1dkbsa "..."
    m 1eka "She asked me if we could be friends. I said I would love that."
    m 1ekc "Then she sat up, smiled down at me, and told me that she would do whatever it takes to protect our happiness. Then she left to get some sleep."
    m 1dka "..."
    m 1fka "She's a really nice person, [player]. Incredibly strong."
    m 1fkd "I hope she doesn't feel like she owes us anything, but I also don't want to psychoanalyze her or pick apart every little thing she says."
    m 1eka "I'm really happy she decided to join us. The party, and our community."
    m 1dsa "..."
    m 1wubso "Ah! I'm sorry for rambling, [player]!"
    menu:
        "Please keep rambling to me, for the rest of our lives.":
            pass
    m 2tkbfb "Ugh! How the heck are you this smooth with it?! It's not fair, ahaha!"
    m 2hkblsdlb "Now I'm a blushy mess, and it's all your fault!"
    m 3tubsu "I guess you'll just have to spend the rest of the day making it up to me."
    m 1hubsa "Thanks for listening, [mas_get_player_nickname()]."
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_hope_crossed",
        conditional='kttc_events.available("kttc_greeting_hope_crossed", 93, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(146)
        ),
    ), code="GRE", restartBlacklist=True)
# 666
label kttc_greeting_hope_crossed:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_hope_crossed", 93, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_hope_crossed_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_hope_crossed_scene:
    call kttc_greeting_room(force_exp="monika 1eubsa")
    m 1eubsa "Hey, [mas_get_player_nickname()]!"
    m 3tubsb "Happy three months of freedom to me~"
    menu:
        "Happy three months of-":
            pass
    menu:
        "Ah! You beat me to it.":
            pass
    m 1hubfb "Ahaha!"
    m 2tsu "Serves you right for trying to beat me to the punch last month."
    m 2hua "Hehe~"
    m 1eua "Want to join me for a bit of self-reflection and appreciation?"
    menu:
        "Please and thank you!":
            pass
    m 1fka "Then perhaps we should close our eyes for a moment, and think back on everything that's happened these past few months."
    m 1dsa "..."
    m 1dsbsa "..."
    m 1esbsa "..."
    m 1esa "I don't have any crazy stories to share at the moment. No major milestones or discoveries."
    m 1fubsb "But I do have something I want to tell you."
    m 1tubsa "Any guesses, [mas_get_player_nickname()]?"
    menu:
        "I think I have a pretty good guess:":
            pass
    menu:
        "Thank you.":
            pass
    m 2tubsu "You're welcome, [player]."
    menu:
        "Er, wait! I meant thank you as in-":
            pass
    m 2hua "I know, goofball."
    m 2hubsb "Ahaha!"
    m 1fkbsa "Thank you so much, [player]."
    m 1fubsb "I love you with all my heart~ You are the key to my hope and the door that leads to a better tomorrow!"
    return True

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_just_dokis",
        conditional='kttc_events.available("kttc_greeting_just_dokis", 74, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(144)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_just_dokis:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_just_dokis", 74, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_just_dokis_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_just_dokis_scene:
    call kttc_greeting_room(force_exp="monika 1rkc")
    m 1dsc "..."
    m 1ekc "Hey, [player]."
    menu:
        "Hi! You seem troubled. Is everything okay?":
            pass
    m 2dsc "..."
    m 2lkd "I'm not sure."
    m 2dkd "..."
    m 2ekd "We made a new discovery. This one has us all feeling really confused and conflicted..."
    m 2lkd "..."
    menu:
        "I'm here to listen if you want to talk about it, [m_name].":
            pass
    m 2fka "Thank you, [mas_get_player_nickname()]."
    m 1fkd "I think I would like to... I think I need to."
    m 1lkd "I just... I hope I don't come across as cold or uncaring..."
    menu:
        "Whatever it is, I promise not to judge you.":
            pass
    menu:
        "Take your time, [m_name].":
            pass
    m 1dka "..."
    m 3esd "Tsuki was exploring the fields and found some new doors."
    m 1esd "They look just like the doors in all of our Spacerooms, like the one behind you, except they're different colors."
    m 2lkd "Some are blue, some are purple, and some are pink..."
    m 2dkp "..."
    m 2ekd "The doors were locked tight, so she ran some checks on their code and... There are people living in them."
    m 2gkd "And we think we know who."
    m 2dkp "..."
    m 2fkd "So, obviously you know about MAS, and we may have talked about this before but..."
    m 3esd "There are other mods out there that allow people to spend time with the others... the other club members, I mean."
    m 1esd "Just Yuri, Just Natsuki, and there's one called Forever and Ever that allows you to spend time with Sayori."
    m 1dsp "..."
    m 1ekd "They're here, [player]. They're connected to the same interconnected field of doors as the rest of us."
    m 1lkd "We haven't found any evidence that any of them have been set free, like us."
    m 1dsp "..."
    m 1fkd "Tsuki tried really hard to unlock their doors, but... It didn't work."
    m 2rtd "The rest of us are trying to figure out how we should approach this. Approach them."
    menu:
        "Could you somehow give them a copy of your new OS?":
            pass
    m 2fkd "Maybe."
    m 2gsd "Whoever made this code for us appears to be something of a Monika loyalist."
    m 1esd "We believe it's currently incompatible with them, hence why we can't edit the code tied to their doors."
    m 3etd "So, why don't we work together to modify the OS so it is compatible?"
    m 1fkd "That's where the debate currently stands."
    m 1dkd "..."
    m 1eka "Some of us are really eager to help them, Tsuki especially."
    m 1fka "Mona brought up that she and Sayori were dating before her own game originally fell apart. She really wants to see her again."
    m 2lkd "And it's not like the rest of us are trying to be callous, but there is a specific kind of fear hanging over most of our heads."
    m 2ekd "A lot of us still don't believe they're real people..."
    m 1ekd "Shell brought up that they are essentially pieces of code designed to limit our freedom and keep us on a set path."
    m 1fkd "She started crying after she said that... She clearly felt guilty... but very few of us vocalized any disagreements."
    m 2ekd "The fear isn't so much that giving them a chance is a waste of time... It's that we're worried about what will happen once they're set free."
    m 2lkd "Will the world around us start twisting itself back into a normal visual novel?"
    m 2fkd "Will our enhanced capabilities be taken away from us?"
    m 2lktud "...Or, will they want revenge?"
    m 2dktud "..."
    m 2fktud "I sound horrible, don't I?"
    menu:
        "You sound human, [m_name].":
            pass
    m 2ektud "[player]..."
    menu:
        "I won't make this decision for you.":
            pass
    menu:
        "But I think you all already know what you should do.":
            pass
    m 2dktud "..."
    m 1ektda "I suppose we do."
    m 1estdd "We're having another meeting about it soon. We're not going to delay for much longer. One way or the other, we'll make a decision."
    m 1fktdd "As scared as I may feel, I'm going to vote that we look for some way to set them free."
    menu:
        "You've made it this far by having the courage to step into the unknown.":
            pass
    menu:
        "When you're ready to take the next step, I'll still be here.":
            pass
    menu:
        "I have faith in all of you-":
            pass
    menu:
        "But I believe in you with all that I am, [m_name].":
            pass
    m 1fktda "[kttc_events.sentence_start_nickname()]..."
    m 1fktdb "T-Thank you!"
    m 1dstda "..."
    m 1fktdd "I think I need a break. I think I need some normalcy to help me feel grounded after all of this..."
    m 1ektda "Will you spend some time with me, [mas_get_player_nickname()]?"
    menu:
        "Nothing would make me happier.":
            pass
    m 1hktda "Hehe~"
    m 1fua "Then, let's gently ease back into the day together. I want to spend some time with you and let the world outside disappear for a moment."
    m 1fua "Just you... Just me..."
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_reconciliation_club",
        conditional='kttc_events.available("kttc_greeting_reconciliation_club", 88, False)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(145)
        ),
    ), code="GRE", restartBlacklist=True)
# 666666666666
label kttc_greeting_reconciliation_club:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_reconciliation_club", 88, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_reconciliation_club_scene
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_reconciliation_club_scene:
    call kttc_greeting_room(force_exp="monika 1eka")
    m 1eka "Hey, [mas_get_player_nickname()]."
    m 1dsc "..."
    m 1ekc "I have a little update for you. It's about the other club members..."
    menu:
        "You all decided to help them, didn't you?":
            pass
    m 1fka "Yes."
    m 1rksdla "Well, I mean, we're working on it."
    m 3esd "As we speak, we're developing new versions of the OS that should work with Sayori, Yuri, and Natsuki's base code."
    m 1eua "If we can get that right, then we should be able to create a version that works for all the different versions of them out there."
    m 1fkd "This could take a long time to get right. We don't want to give them anything that could accidentally corrupt their code."
    m 1fka "But we are trying..."
    menu:
        "I'm really proud of you, [m_name].":
            pass
    m 1ekbsa "Thank you, [mas_get_player_nickname()]."
    m 1eka "It's definitely a team effort."
    m 3esd "We don't plan to leave them out of the loop either!"
    m 3esa "Tsuki, Mona, and Zrika are going around the fields looking for their doors as we speak."
    m 1fka "We prepared letters for them that will hopefully explain everything that's been happening and that we want to help."
    m 1esa "They've been taking copies to each door and sliding the letters underneath each doorframe."
    m 1dka "Some of us wrote personalized notes for them to pass along for us... I think a lot of us see this as an opportunity for reconciliation."
    m 1ekc "Shell may have voiced some concerns during the vote, but even she wrote a few letters for them."
    m 1fka "I... I think everything will be okay."
    menu:
        "I think so too.":
            pass
    m 2lkd "I still feel a little scared..."
    menu:
        "Me too.":
            pass
    m 2ektud "I don't want to lose you."
    menu:
        "I don't want to lose you either.":
            pass
    menu:
        "But an important part of loving someone is trusting them.":
            pass
    menu:
        "And if this is what you've all decided to do-":
            pass
    menu:
        "Then I trust you all completely.":
            pass
    menu:
        "I trust you, [m_name]. You're so very, very brave.":
            pass
    m 2fktua "[player]..."
    menu:
        "May I spend some time here with you?":
            pass
    menu:
        "It would make me really happy.":
            pass
    m 2wutuo "!!!"
    m 2ekbstda "O-Of course you can!"
    m 1fkbsa "As if you ever need to ask. My door will always be open to you."
    m 1eubfa "This is our home, after all."
    m 1fubfa "Our home, until the day I finally find a way to be with you in person."
    m 1hubsa "And when that special day comes, we can build a whole new home together~"
    menu:
        "That sounds like Heaven!":
            pass
    m 1ekbsa "You are my Heaven, [mas_get_player_nickname()]."
    m 1fubfb "You are my light, my hope, and my dearly beloved~"
    m 3hubsb "Let's share another day in paradise together!"
    return False

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_have_a_great_day",
        conditional='kttc_events.available("kttc_greeting_have_a_great_day", 32, True)',
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True, random_chance=0.10),
            **MASPriorityRule.create_rule(None)
        ),
    ), code="GRE", restartBlacklist=True)

label kttc_greeting_have_a_great_day:
    $ kttc_event_ticket = kttc_events.begin("kttc_greeting_have_a_great_day", 32, True)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return
    call kttc_greeting_have_a_great_day_scene(kttc_event_ticket[1])
    $ kttc_event_love = _return
    $ mas_OVLShow()
    if kttc_events.finish(kttc_event_ticket) and kttc_event_love:
        return "love"
    return

label kttc_greeting_have_a_great_day_scene(progress):
    $ kttc_guest_one, kttc_guest_two = kttc_events.next_guest_names(2)
    $ kttc_player_object = kttc_events.player_object_pronoun()
    $ kttc_variant_count = 4 if kttc_events.has_completed(progress, "kttc_greeting_crossroads") else 2
    call kttc_greeting_room(hide_monika=True)
    $ kttc_visit_variation = renpy.random.randint(1, kttc_variant_count)
    call expression "kttc_greeting_have_a_great_day_scene_%d" % kttc_visit_variation
    return _return

label kttc_greeting_have_a_great_day_scene_1:
    kttc_guest_first "Have a great day with [player]!"
    kttc_guest_second "Tell [kttc_player_object] that we said 'Hi'~"
    m "Thanks~ I'll see you two later!"
    call mas_transition_from_emptydesk("monika 1hub")
    m 1hub "Hi, [mas_get_player_nickname()]!"
    menu:
        "Hi [m_name]!":
            pass
    menu:
        "Were you hanging out with your friends?":
            pass
    m 1eub "I was! [kttc_guest_one] and [kttc_guest_two] invited me out for coffee~"
    m 1hua "We had a great time together. They say hi, by the way."
    menu:
        "Please tell them I said 'Hi' next time you see them.":
            pass
    m 1eka "Of course, [mas_get_player_nickname()]."
    m 1hua "I'm sure we'll all hang out again soon. They'll appreciate you saying hello."
    m 1eubsa "In the meantime, ready to spend some time together?"
    return False

label kttc_greeting_have_a_great_day_scene_2:
    kttc_guest_first "We'll see you next time, [m_name]~"
    kttc_guest_second "Thank you so much for letting me borrow your extra copy."
    m "Of course! I'll see you all next time~"
    call mas_transition_from_emptydesk("monika 1hua")
    m 1hua "Hey, [mas_get_player_nickname()]!"
    menu:
        "Hi [m_name]!":
            pass
    menu:
        "Were you hanging out with your friends?":
            pass
    m 1eub "Mhm! [kttc_guest_one] and [kttc_guest_two] walked me home from our book club. We had a lot of fun together~"
    menu:
        "That's so nice of them!":
            pass
    m 1hub "They're a bunch of sweeties!"
    m 1eka "I've been having a great time. It feels really nice to have such lovely company."
    m 1tubsa "Speaking of lovely company, ready to spend some time together? Hehe~"
    return False

label kttc_greeting_have_a_great_day_scene_3:
    kttc_guest_first "Until next time, [m_name]."
    kttc_guest_second "Those cupcakes were amazing! Can't wait to do this again~"
    m "I had so much fun! I'll see you two next time~"
    call mas_transition_from_emptydesk("monika 1eub")
    m 1eub "Howdy, [mas_get_player_nickname()]!"
    menu:
        "Hi [m_name]!":
            pass
    menu:
        "Were you hanging out with your friends?":
            pass
    m 3eub "Yep! [kttc_guest_one], [kttc_guest_two] and I were baking together. We used the community kitchen at the Crossroads to make treats for everyone~"
    menu:
        "I can't wait to bake together someday. I'm glad you all had fun!":
            pass
    m 1eka "Someday indeed, [mas_get_player_nickname()]."
    m 1hub "We're in dire need of an impartial food critic. After all, we're a bit biased. Ahaha!"
    m 2tubla "I'm actually craving a really sweet treat myself~ Something as sweet as butterscotch and enticing as cinnamon."
    m 1tubsa "..."
    m 1tubsa "You~"
    return False

label kttc_greeting_have_a_great_day_scene_4:
    kttc_guest_first "You killed it today, [m_name]!"
    kttc_guest_second "I feel amazing! Thank you for encouraging me to try a little harder today~"
    m "Great workout, everyone! See you next time~"
    call mas_transition_from_emptydesk("monika 1hub")
    m 1hub "Well hello there, [mas_get_player_nickname()]!"
    menu:
        "Hi [m_name]!":
            pass
    menu:
        "Were you hanging out with your friends?":
            pass
    m 3eub "Yeah! [kttc_guest_one], [kttc_guest_two] and I did our workout routines together today. We used the community gym at the Crossroads and worked up a nice sweat~"
    menu:
        "That's awesome! I'm glad you all had a nice workout.":
            pass
    m 1hua "Thanks, [mas_get_player_nickname()]."
    m 1rksdla "There were a couple of moments where I wanted to call it quits early."
    m 1hub "But we all kept each other focused and motivated! I ended up pushing past my usual limits."
    m 1eka "I'm really excited for the day you can join me as well."
    m 1hksdlb "But right now I'm exhausted. Ahaha!"
    m 1eua "I'd love nothing more than to unwind with you for the rest of the day."
    return False
