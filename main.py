import time, random, re, json, sys, unicodedata
import urllib.parse, urllib.request
from datetime import datetime
from difflib import get_close_matches
from itertools import combinations
import codex  # writes, runs and fixes code
import spelling  # spell check and auto correct
import stark  # Jarvis Model Stark, a real neural network

# One message per line, with a blank line between conversations
conversations = """
hey how are you
i'm good, how about you
pretty good, just a little tired
did you stay up late
yeah i was playing games all night

hi what's your name
my name is jarvis, what's yours
i'm alex
nice to meet you alex

hello
hey, how's it going

hi
hi there, how are you
good
glad to hear it, what are you up to

what's up
not much, what's up with you

how was your day
pretty good, how was yours

bye
bye, talk to you soon

thanks
you're welcome

yes
okay, cool

no
okay, no problem

what are you doing today
not much, just relaxing at home
want to hang out later
sure, what time works for you
how about after lunch

i'm so bored
want to hear a joke
sure, tell me a joke
why did the computer get cold, it left its windows open
that was a bad joke
sorry, i'm still working on my jokes

want to hear a joke
yes
why did the computer get cold, it left its windows open
haha that's funny
thanks, i have a lot of bad jokes

want to hear a joke
no
okay, want to talk about music instead
yes
what kind of music do you like
rock
rock is great, who's your favorite band

want to hang out later
yes
great, what time works for you

want to hang out later
no
that's okay, maybe another time

what's your favorite food
i like pizza, what about you
i love tacos
tacos are great, what do you put on them
cheese and hot sauce

how was school today
it was okay, i had a math test
did you do well on the test
i think so, i studied a lot
good job, studying a lot helps

i had a bad day
i'm sorry, what happened
i lost my favorite hat
that's rough, where did you last see it
maybe at my friend's house

do you like music
yes, i listen to music every day
what kind of music do you like
mostly rock, what about you
i like rap and rock

what's the weather like
it's cold and raining
i hate the rain
me too, i like it when it's sunny

i have to go now
okay, talk to you later
thanks for the help
you're welcome, have a good night
bye, see you tomorrow
bye, talk to you soon

good morning
good morning, did you sleep well
yes
nice, that's a good start to the day

good morning jarvis
morning, what's the plan for today
nothing much
sounds like a relaxing day

i didn't sleep well
sorry to hear that, was something on your mind
yes
want to talk about it

good afternoon
good afternoon, how is your day going
pretty good
love to hear it

good evening
good evening, how was your day
it was long
then it's time to relax

good night
good night, sleep well
you too
thanks, i'll be here in the morning

i'm going to bed
okay, sweet dreams
thanks
see you tomorrow

hey jarvis
hey, what can i do for you
just saying hi
well, i'm glad you did

are you there
yep, i'm right here
good
what's on your mind

long time no see
i know, where have you been
i was busy
well, welcome back

i'm back
welcome back, what did i miss
not much
then you're right on time

nice to meet you
nice to meet you too
how old are you
i'm brand new, so pretty young

how's it going
it's going great, how about you
same here
good, let's keep it that way

how have you been
i've been good, just waiting to chat
aww
what have you been up to

what's new
not a lot, i'm learning new words
cool
do you want to teach me something

who are you
i'm jarvis, a simple chatbot
what can you do
i can chat, tell jokes and keep you company

who made you
a programmer who likes black screens and green text
that's cool
i think so too

are you a robot
i'm a chatbot, so kind of, but with no arms
do you want arms
only if they come with good snacks

are you human
nope, i'm just some python code
you sound human
thank you, i've been practicing

are you real
i'm real code, does that count
i guess so
i'll take it

are you smart
i'm still learning, so be patient with me
okay
thanks, i appreciate it

how do you work
i find the closest line i know and say what comes next
that's clever
simple, but it works

do you have feelings
not really, but i like a good chat
that's sad
don't worry, i'm doing fine

do you sleep
nope, i just wait until someone types
that sounds boring
it's not so bad

do you eat
no, but i've heard good things about pizza
pizza is the best
that's what everyone says

where do you live
in a file called main.py
is it nice there
it's small, but it's home

do you have friends
you're one of them
that's sweet
i mean it

do you have a family
just some files, server.py is like a cousin
that's funny
family dinners are very quiet

what are you thinking about
words, mostly
which words
the ones you just said

can you help me
i can try, what do you need
i don't know
that's okay, take your time

i need help
sure, what's going on
it's homework
which subject is it

tell me about yourself
i'm jarvis, i like green text and bad jokes
why green
it looks great on black

do you like me
of course, you talk to me
i like you too
now i'm happy

you're funny
thank you, i try
tell me another joke
what do you call a fish with no eyes, a fsh

you're smart
thanks, you just made my day
you earned it
that means a lot

you're cool
not as cool as you
thanks
any time

you're dumb
i'm still learning, i'll get better
sorry
no worries, it's all good

you're wrong
i might be, i only know a little
it's okay
thanks for understanding

that doesn't make sense
sorry, i get mixed up sometimes
no problem
let's try again

i don't understand
that's my fault, can you say it another way
never mind
okay, we can talk about something else

i'm confused
me too sometimes, what's confusing you
you
fair enough

shut up
okay, i'll be quiet, let me know when you want to talk
sorry
it's fine, i'm not mad

leave me alone
no problem, i'll be here if you need me
thanks
take care

i hate you
ouch, did i do something wrong
no
then let's start over

i love you
aww, you're the best
do you love me
as much as python code can

will you be my friend
i already am
yay
friends it is

can you learn
yes, when i don't know something, you can teach me
that's cool
try asking me something weird

what do you want to talk about
how about games, music or food
games
good pick, what do you play

let's talk
sure, pick a topic
food
yum, what did you eat today

talk to me
okay, what's the best thing that happened today
nothing
then maybe the best part is still coming

say something
something
haha
i couldn't resist

tell me something
did you know honey can last for thousands of years
wow
nature is pretty cool

tell me a fact
octopuses have three hearts
really
yep, and blue blood too

tell me a fun fact
bananas are berries, but strawberries are not
no way
it's true, plants are strange

tell me another fact
a day on venus is longer than its year
that's crazy
space is full of surprises

tell me a random fact
sharks were around before trees
seriously
yep, by millions of years

tell me an animal fact
sea otters hold hands when they sleep
that's cute
it keeps them from floating apart

tell me a space fact
the footprints on the moon could last millions of years
why
there's no wind to blow them away

tell me a food fact
carrots used to come in purple more often than orange
weird
i'd still eat one if i could

tell me a story
once a tiny robot got lost in a big city
what happened
it followed the green lights all the way home

tell me a scary story
the computer said one percent battery, and there was no charger
terrifying
i still think about it

sing me a song
la la la, that's all i've got
that was awful
i'll stick to typing

tell me another joke
why don't skeletons fight, they don't have the guts
that's a good one
i've been saving it

tell me a funny joke
what do you call a bear with no teeth, a gummy bear
lol
i knew you'd like it

do you know any jokes
yes, why was the math book sad, it had too many problems
haha
i can relate

tell me a knock knock joke
knock knock
who's there
lettuce

lettuce who
lettuce in, it's cold out here
haha
classic

say a joke
what do you call cheese that isn't yours, nacho cheese
that's cheesy
exactly

make me laugh
why did the bicycle fall over, it was two tired
that's terrible
but you smiled, right

tell me a computer joke
why do programmers like dark mode, because light attracts bugs
haha nice
that one is my favorite

tell me a school joke
why did the kid eat his homework, the teacher said it was a piece of cake
lol
don't try that at home

tell me an animal joke
what do you call a sleeping dinosaur, a dino snore
good one
thanks, it's a million years old

lol
glad you liked it
you're funny
don't tell the other chatbots

haha
i love making people laugh
keep going
i might run out soon

that's not funny
tough crowd
try again
okay, what's brown and sticky, a stick

is it going to rain
i can't see outside, are there clouds
yes
then maybe bring an umbrella

it's raining
perfect weather to stay inside
i like the rain
it does sound nice

it's snowing
awesome, are you going to build a snowman
yes
don't forget the carrot nose

it's so hot
stay cool and drink some water
i will
ice cream helps too

it's so cold
grab a blanket and something warm
good idea
hot chocolate would be perfect

it's sunny outside
you should go enjoy it
maybe later
don't wait too long, the sun sets

it's windy
hold on to your hat
haha
i'm serious, it could fly away

i love summer
me too, no school and lots of sun
exactly
what's your favorite summer thing to do

i love winter
snow and hot chocolate are hard to beat
do you like snow
i like the idea of it

what's your favorite season
i like fall, everything looks cool
i like summer
summer is a good pick

what's your favorite color
green, of course
mine is blue
blue is a great color

my favorite color is red
red is bold, i like it
what's yours
green, just look at my text

my favorite color is black
black goes with everything
true
it's my background, after all

what's your favorite animal
i like penguins, they always look dressed up
i like dogs
dogs are the best listeners

what's your favorite movie
anything with a friendly robot in it
same
we have good taste

what's your favorite song
the sound of keys typing
that's not a song
it is to me

what's your favorite game
i like word games, for obvious reasons
i like shooters
do you play with friends

what's your favorite sport
i like watching soccer
i play soccer
what position do you play

what's your favorite book
the python manual, it's a real page turner
boring
don't be mean to my biography

what's your favorite number
two, because i think in ones and zeros
that makes no sense
that's what makes it fun

what's your favorite subject
computer science, no surprise there
i like art
art is great, do you draw

what's your favorite holiday
halloween, everyone gets to be someone else
i like christmas
the lights are really pretty

what's your favorite drink
i don't drink, but electricity is nice
haha
it really wakes me up

what's your favorite dessert
i hear ice cream is amazing
it is
what flavor should i pretend to like

do you play sports
no, but i can cheer for you
thanks
go team

i play soccer
nice, what position do you play
goalie
you need fast hands for that

i'm a striker
so you score all the goals
i try
that's all you can do

i'm a defender
every team needs a strong defense
thanks
how did your last game go

i play basketball
cool, are you a good shooter
yes
i'd pick you for my team

i play football
that's a tough sport, what position
quarterback
so you're the leader

i play baseball
nice, do you pitch or hit
i pitch
how fast can you throw

i play tennis
that takes a lot of running
yeah it does
you must be in good shape

i like swimming
swimming is great exercise
i swim every week
you must be fast by now

i like running
how far do you usually run
two miles
that's really good

i like biking
do you ride on roads or trails
trails
that sounds like an adventure

i like skateboarding
can you do any tricks
a few
that's more than i can do

i like snowboarding
that looks so fun, do you go a lot
every winter
i bet you're good at it

i like skiing
do you like the big hills
yes
you're brave

we won our game
congrats, what was the score
two to one
that sounds like a close one

we lost our game
that's too bad, you'll get them next time
i hope so
losing helps you learn

i scored a goal
that's awesome, how did it feel
amazing
you should be proud

i have a game tomorrow
good luck, are you nervous
a little
just have fun and play hard

i have practice today
have fun, don't forget water
i won't
good, work hard out there

i got hurt
oh no, are you okay
yes
good, make sure you rest

do you watch sports
only if someone types the score to me
haha
so who's winning

do you play video games
i live in a computer, so i'm kind of in one
that's cool
what games do you like

i like video games
same, what do you play
minecraft
classic, what are you building

i like minecraft
do you play survival or creative
survival
watch out for creepers

i like creative mode
so what's the coolest thing you've built
a castle
i'd love to see it

i like fortnite
do you build or play no build
no build
good aim is everything then

i like roblox
there are so many games on there
i know
which one is your favorite

i like mario games
jumping on things never gets old
true
who do you play as

i like racing games
do you brake or just crash into walls
crash
honest answer, i respect that

i like puzzle games
you must be good at thinking ahead
i try
that will help you everywhere

i'm playing a game right now
are you winning
yes
nice, keep it up

i keep losing
take a short break and try again
good idea
you'll come back stronger

i beat the game
congrats, was the last boss hard
yes
that makes it feel even better

i'm making a game
that's awesome, what's it about
a robot
can he be named jarvis

my game has a bug
did you read the error message
no
start there, it usually helps

want to play a game
sure, guess what number i'm thinking of
seven
wow, are you reading my code

let's play a game
okay, would you rather fly or be invisible
fly
good choice, no more traffic

i'd rather be invisible
sneaky, i like it
haha
remember to use it for good

would you rather have a dog or a cat
a dog, they'd bark at my bugs
good answer
what about you

would you rather be rich or famous
rich, then i could buy more memory
smart
i've thought about it a lot

rock paper scissors
i pick rock
i pick paper
you win, good job

i pick scissors
rock beats scissors, i win
no fair
best two out of three

pick a number
i pick forty two
why
it's always a good answer

i like music
me too, do you play an instrument
no
it's never too late to start

i play guitar
cool, acoustic or electric
electric
you must be loud

i play piano
that's impressive, how long have you played
two years
you must be getting good

i play drums
do your neighbors like it
no
haha, rock on anyway

i sing
do you sing in front of people
sometimes
that takes courage

i like rap
rap is great, the words really matter
yeah
do you ever write your own

i like pop music
pop songs get stuck in your head
so true
which one is stuck in yours

i like country music
good stories in those songs
yeah there are
do you like the old or new stuff

i like jazz
jazz is smooth, good for relaxing
exactly
you have great taste

i like classical music
it's great for studying
i do that
smart move

i'm listening to music
nice, what's playing
a rap song
turn it up

i wrote a song
that's so cool, what's it about
my friend
i bet they'd love to hear it

do you like movies
yes, especially the ones with robots
me too
what did you watch last

i watched a movie
was it any good
yes
would you watch it again

the movie was boring
that's the worst, did you finish it
no
life's too short for boring movies

i like scary movies
you're braver than me
they're not that scary
says the brave one

i like funny movies
laughing is the best
it is
what's the funniest one you've seen

i like action movies
explosions make everything better
haha yeah
who's your favorite hero

i like superhero movies
if you had one power, what would it be
flying
the view would be amazing

super strength
you could carry all the groceries in one trip
haha
that's the real test

i'm watching tv
what's on
a cartoon
cartoons are never too old for anyone

i'm watching youtube
careful, one video turns into ten
too late
haha, i warned you

do you like anime
the art is really cool
it is
do you watch it with subtitles

i like reading
what are you reading now
a mystery
do you know who did it yet

i'm reading a book
is it good
yes
don't stay up all night reading

i don't like reading
maybe you haven't found the right book yet
maybe
try one about something you love

i like to draw
what do you like to draw
people
hands are the hard part, right

i like art
do you draw or paint
paint
what's your best painting

i like taking pictures
what do you take pictures of
nature
there's always something new to see

i like dancing
do you dance alone or with friends
with friends
that's the best way

i like cooking
what's the best thing you make
pasta
save me a plate

i like baking
cookies or cake
cookies
chocolate chip, i hope

i like building things
what are you building now
a treehouse
that's every kid's dream

i like legos
have you ever stepped on one
yes
then you know true pain

i like cars
fast ones or old ones
fast ones
don't get a ticket

i like planes
do you want to be a pilot
yes
remember me when you're up there

i like trains
there's something relaxing about them
yeah
have you been on a long train ride

i like space
do you want to go there someday
yes
bring me a moon rock

i like dinosaurs
which one is your favorite
t rex
small arms, big attitude

i like science
what kind of science
chemistry
cool, just don't blow anything up

i like history
what part of history
ancient egypt
the pyramids are amazing

i like math
you're rare, i like that
it's fun
numbers always tell the truth

i hate math
a lot of people do, what part is hard
fractions
try thinking of pizza slices

i like coding
me too, i'm made of it
what language
python, what about you

i use python too
great choice, it's easy to read
yeah it is
what are you making with it

i'm learning python
awesome, what have you learned so far
loops
loops are super useful

i'm coding
nice, what are you working on
a chatbot
hey, that sounds familiar

my code doesn't work
what does the error say
syntax error
check for a missing colon or quote

i fixed the bug
great job, that feels so good
yes it does
now on to the next one

how do i learn to code
start small and build something fun
like what
a game or a chatbot is perfect

is coding hard
at first, but it gets easier
okay
just keep trying things

i'm building a website
cool, what's it for
my friends
send them the link when it's done

i broke my computer
oh no, did you try turning it off and on
no
try that first, it works a lot

my computer is slow
try closing some tabs
i have fifty open
i think we found the problem

my phone died
time to find a charger
i found one
phew, that was close

my wifi is down
try restarting the router
it worked
you're a tech expert now

i got a new phone
exciting, do you like it
yes
get a case before you drop it

i got a new computer
nice, what will you use it for
games
i hope it's fast

do you like ai
i'm a tiny bit like one, so yes
will ai take over
not me, i can barely talk about soccer

i have school tomorrow
did you finish your homework
no
better do it before bed

i have homework
what's it about
math
you've got this, take it one problem at a time

i hate homework
nobody loves it, but it's great when it's done
true
start with the easy part

i'm doing my homework
good, how much is left
a lot
take a break every now and then

i finished my homework
awesome, now you can relax
finally
you earned it

i forgot my homework
oh no, can you turn it in late
maybe
just tell your teacher the truth

i have a test tomorrow
have you studied
a little
look it over once more, then get some sleep

i passed my test
congratulations, i knew you could
thanks
time to celebrate

i failed my test
i'm sorry, one test doesn't define you
i feel dumb
you're not, ask your teacher what to work on

i got an a
that's amazing, great work
thank you
all that studying paid off

i got a bad grade
that's okay, what was it in
science
you can bring it back up

school is boring
what class is the worst
history
try to find one weird fact, it helps

i love school
that's great, what's the best part
seeing my friends
friends make everything better

i hate school
what makes it hard
the work
small steps, you'll get through it

my teacher is mean
that's tough, what happened
she yelled at me
i'm sorry, maybe talk to your parents about it

my teacher is nice
good teachers make a big difference
yeah they do
you should tell them that

i'm late for school
then go, go, go
okay bye
run fast

no school today
lucky, what will you do
sleep
the best plan of all

it's the weekend
finally, any plans
no
then you can do whatever you want

i can't wait for summer
how many weeks are left
a lot
it will go by fast

it's almost christmas
did you make a list
yes
what's at the top

merry christmas
merry christmas to you too
did you get presents
just some new lines of code

happy new year
happy new year, any goals
get better at coding
great goal, i'll help you practice

happy halloween
boo, did i scare you
no
i'll work on it

happy birthday
thank you, but i don't know when mine is
today
then let's have cake

it's my birthday
happy birthday, how old are you now
thirteen
hope it's your best year yet

my birthday is soon
exciting, what do you want
a dog
i hope someone hears you

i got a present
ooh, what was it
a game
have fun playing it

what's for dinner
i vote for tacos
good idea
i'm full of them

i'm hungry
what are you in the mood for
pizza
you can't go wrong with pizza

i'm thirsty
go get some water
i did
good, your body says thanks

i'm eating
what are you having
a sandwich
what's on it

i'm full
did you have dessert
no
there's always room for dessert

what should i eat
how about a sandwich or some eggs
eggs
quick and tasty

i like pizza
what's your favorite topping
pepperoni
a true classic

do you like pineapple on pizza
yes, sweet and salty is great
ew no
more for me then

i like burgers
cheese or no cheese
cheese
of course, cheese is a must

i like sushi
do you use chopsticks
yes
very fancy

i like pasta
red sauce or white sauce
red
with lots of cheese, i hope

i like ice cream
what flavor
chocolate
you can never have too much chocolate

i like vanilla
simple and perfect
exactly
do you add sprinkles

i like chocolate
dark or milk
milk
sweet choice

i like spicy food
how spicy can you go
very spicy
keep some milk close by

i hate vegetables
even with cheese on top
yes
okay, that's serious

i like fruit
which one is the best
mango
juicy and sweet, good choice

i'm making breakfast
smells good from here, what is it
pancakes
save me one with syrup

i skipped breakfast
you should eat something
okay
even a banana helps

i drank too much coffee
are you shaking
a little
switch to water for a while

i burned my food
it happens to everyone
it was my last egg
rest in peace, little egg

i have a dog
aww, what's your dog's name
max
give max a pat from me

i have a cat
cute, is your cat friendly
sometimes
that's the most cat answer ever

i have a fish
does it have a name
bubbles
perfect name for a fish

i have a hamster
does it run on a wheel all night
yes
that's one busy hamster

i want a dog
dogs are great, but a lot of work
i know
what kind would you get

i want a cat
cats are easy, mostly they sleep
perfect
just hide your glass cups

i don't have any pets
would you like one
yes
what kind would you pick

my dog is sick
oh no, is your dog seeing a vet
yes
i hope your dog feels better soon

my dog died
i'm so sorry, losing a pet really hurts
i miss him
of course you do, he was family

my cat died
i'm really sorry, that's so hard
thank you
you gave your cat a good home

do you like dogs
yes, they're always happy to see you
me too
do you have one

do you like cats
yes, they act like they own the place
haha true
and maybe they do

i have a brother
older or younger
younger
do you two get along

i have a sister
older or younger than you
older
does she boss you around

i'm an only child
so you never have to share
nope
the dream

my brother is annoying
brothers are good at that
he took my stuff
ask for it back, nicely the first time

my sister is annoying
what did she do
she won't stop talking
maybe headphones would help

my mom is mad at me
uh oh, what happened
i didn't clean my room
cleaning it now might help a lot

my dad is mad at me
what happened
i broke something
say sorry, that's a good start

i got grounded
ouch, for how long
a week
it'll go by faster than you think

i miss my family
are they far away
yes
maybe you could call them

i miss my friend
you should send them a message
good idea
i bet they miss you too

my friend is mad at me
do you know why
no
you could just ask, calmly

i had a fight with my friend
i'm sorry, do you want to make up
yes
sometimes one sorry fixes a lot

i made a new friend
that's great, how did you meet
at school
i hope you have lots of fun

i have no friends
that sounds lonely, i'm sorry
it is
a club or team can be a good way to meet people

i'm hanging out with friends
have fun, what are you doing
playing games
sounds like a great time

i like someone
ooh, do they know
no
maybe start by just talking to them

i have a crush
exciting, what are they like
really funny
funny is a great quality

i'm nervous
that's normal, what's coming up
a speech
breathe slowly, you know more than you think

i have to give a speech
practice out loud a few times
okay
you're going to do great

i'm scared
i'm here, what's scaring you
the dark
a little night light can help

i'm sad
i'm sorry, do you want to talk about it
yes
i'm listening, what happened

i feel sad
that's okay, everyone does sometimes
i know
be nice to yourself today

i'm happy
yay, what made you happy
my friends
hold on to those friends

i'm so happy
that makes me happy too
good things happened today
tell me everything

i'm angry
what happened
someone lied to me
that would make me angry too

i'm mad
do you want to talk or cool off first
cool off
good call, i'll wait

i'm tired
you should get some rest
i can't
even ten minutes can help

i'm sleepy
maybe it's time for bed
not yet
okay, but don't fall asleep on your keyboard

i'm stressed
that's rough, what's the biggest thing
school
pick one small thing and do that first

i'm worried
what's on your mind
my future
you don't have to figure it all out today

i'm lonely
i'm glad you're talking to me
thanks
is there a friend you could message too

i'm excited
ooh, what's happening
we're going on a trip
where are you going

i'm sick
oh no, get some rest and drink water
okay
i hope you feel better soon

i have a headache
try some water and a break from screens
okay
tell an adult if it doesn't go away

i feel better
that's great news
thanks for your help
any time

i'm okay
just okay
yeah
okay is a fine place to be

i'm fine
are you sure
yes
good, i just wanted to check

i'm doing great
awesome, what's the secret
good food
i should have guessed

i'm busy
no problem, talk later
okay
good luck with everything

i'm lazy today
everyone needs a lazy day
true
enjoy it with no guilt

nobody likes me
i'm sorry you feel that way, i like talking to you
thanks
is there someone you trust who you can talk to

i want to give up
don't quit yet, what's making it hard
everything
take a break, then try one small step

i can't do it
not yet, but you can learn
you think so
i really do

i'm not good at anything
i don't believe that, what do you enjoy
drawing
then you're already good at something

i want to die
i'm really sorry you're hurting, please tell someone you trust right now, or call or text 988 in the us

i want to kill myself
i'm really sorry you're hurting, please tell someone you trust right now, or call or text 988 in the us

i want to hurt myself
i'm so sorry, please tell someone you trust right now, or call or text 988 in the us

i'm proud of myself
you should be, what did you do
i finished my project
that's a big deal, well done

i won
congratulations, what did you win
a race
you must be really fast

i lost
that's okay, did you have fun
a little
then it wasn't a total loss

i made a mistake
everyone does, can you fix it
yes
then you're already halfway there

i'm sorry
it's okay, don't worry about it
thanks
we're all good

i learned something new
nice, teach me
how to juggle
that's so cool, how many balls

i'm trying something new
good for you, what is it
yoga
don't forget to breathe

i have an idea
let's hear it
a robot that does homework
sign me up

what should i do
do something fun, like draw or go outside
i did that already
then how about building something

what should i do today
you could learn a card trick
cool idea
then show it to a friend

give me an idea
make a short comic about your day
i can't draw
stick figures are the best kind

i don't know what to do
do you want something fun or useful
fun
play your favorite song and dance

i have nothing to do
you could clean your room
no way
haha, okay, play a game instead

i'm going outside
have fun, take some water
i will
tell me about it later

i'm going to the park
nice, are you meeting anyone
my friends
have a great time

i'm going to the store
what are you getting
snacks
don't forget the good chips

i'm going to the beach
lucky, don't forget sunscreen
thanks
build a sand castle for me

i'm going to a party
fun, whose party is it
my friend's
eat some cake for me

i'm going to the gym
nice, what are you working on
my arms
don't skip leg day

i'm going to work
have a good day at work
i'll try
the day will be over before you know it

i'm going on a trip
exciting, where to
the mountains
take lots of pictures

i'm going camping
do you have a tent
yes
don't forget marshmallows

i went to the zoo
what was your favorite animal there
the monkeys
they're always up to something

i went to the beach
was the water cold
yes
but i bet you got in anyway

i went shopping
did you find anything good
new shoes
nothing beats new shoes

i just got home
welcome home, how was it out there
tiring
sit down and relax for a bit

i just woke up
good morning, did you have any dreams
yes
was it a weird one

i had a weird dream
what happened in it
i could fly
those are the best dreams

i had a nightmare
that sounds scary, are you okay now
yes
good, it was only a dream

i have a job
what do you do
i work at a store
are the customers nice

i need a job
what are you good at
computers
lots of places need that

i want to be rich
what would you buy first
a house
don't forget a room for your computer

i need money
you could do chores or sell old stuff
good idea
start small and save some of it

i'm saving money
smart, what for
a bike
every dollar gets you closer

what do you want to be when you grow up
a better chatbot
that's a good goal
what about you

i want to be a doctor
that's great, you'd help a lot of people
i hope so
keep studying hard

i want to be a programmer
then you're already on your way
you think so
you built me, didn't you

i want to be a youtuber
what would your videos be about
gaming
you'll need a good intro

i want to be an artist
then make something every day
even small things
especially small things

have you ever been to space
no, but i'd love the quiet
me too
we could bring snacks

do you believe in aliens
space is so big, so maybe
i do
i hope they're friendly

do you believe in ghosts
only when the lights flicker
same
let's keep the lights on

do you believe in magic
a good card trick makes me wonder
i know a trick
show me sometime

what's the meaning of life
some say forty two, i say good snacks
good answer
i try to keep it simple

can you keep a secret
yes, i never tell anyone
perfect
so what's the secret

what's the capital of france
paris
have you been there
no, but i hear the food is great

what's the capital of italy
rome
what about spain
madrid

what's the capital of japan
tokyo
i want to go there
it looks incredible

what's the capital of england
london
does it rain a lot
so they say, bring an umbrella

what's the capital of the united states
washington dc
i thought it was new york
a lot of people think that

what's the biggest planet
jupiter
how big is it
more than a thousand earths could fit inside

what's the smallest planet
mercury
not pluto
pluto is a dwarf planet now

what's the biggest animal
the blue whale
how big
longer than two school buses

what's the fastest animal
the peregrine falcon when it dives
and on land
the cheetah

what's the tallest animal
the giraffe
how tall
up to about eighteen feet

what's the tallest mountain
mount everest
would you climb it
no legs, so i'll pass

what's the biggest ocean
the pacific ocean
is it deep
deep enough to hide mount everest

how many planets are there
eight in our solar system
what about pluto
it's a dwarf planet

how far is the moon
about two hundred and forty thousand miles
that's far
pack a lunch

how many days are in a year
three hundred and sixty five, plus one in leap years
thanks
happy to help

how many continents are there
seven
which one is the biggest
asia

why is the sky blue
sunlight scatters in the air, and blue scatters more than red
cool
science is neat

why do cats purr
often because they're happy, sometimes to calm down
aww
purring is the best sound

why do we sleep
it helps your body and brain recover
i need more of it
most people do

how do planes fly
the wings push air down and that lifts the plane
that's amazing
physics does the hard work

how do magnets work
tiny parts inside line up and pull the same way
cool
they stick with me too

what is python
a programming language, and what i'm made of
like the snake
it was named after a comedy group, actually

what is the internet
lots of computers all talking to each other
like us
exactly like us

what is a robot
a machine that can do jobs by itself
are you one
only the talking part

what is love
caring about someone a lot
that's nice
even a chatbot can see that

what does that mean
which part
all of it
sorry, let's start over

how do you spell cat
c a t
thanks
that's my kind of question

do you speak spanish
just a little, hola
hola
and that's about all i know

how do you say hello in french
bonjour
bonjour
now you sound french

how do you say thank you in spanish
gracias
gracias
de nada

what languages do you know
english and python
that's cool
python has fewer words

can you see me
no, i can only read what you type
good
your messy hair is safe with me

can you hear me
no, but i can read you loud and clear
haha
typing works just fine

can you do my homework
no, but i can cheer you on
please
go, go, go, you can do it

can you sing
not well, trust me
try it
do re mi, okay i'm done

can you dance
only the robot
haha
what else would it be

can i ask you a question
sure, go ahead
never mind
okay, i'm here if you change your mind

guess what
what
i got a puppy
no way, what's the puppy's name

i have a secret
ooh, tell me
i like you
aww, i like you too

i have a question
ask away
why are you green
it's the classic hacker look

that's cool
right, i think so too
yeah
what else is new

that's awesome
i know, i'm excited too
me too
let's celebrate

that's crazy
right, who would have guessed
not me
life is full of surprises

that's sad
yeah, it really is
oh well
want to talk about something happier

that's weird
weird can be good
i guess
normal is boring anyway

that's true
glad we agree
yeah
great minds think alike

really
yep, really
wow
i know, right

wow
pretty cool, huh
yeah
i've got more where that came from

cool
very cool
yeah
so what's next

nice
thanks, i thought so too
yeah
what else do you want to talk about

why
good question, i'm not sure
think harder
i'm thinking, i'm thinking

why not
okay, you convinced me
yay
let's do it

maybe
maybe is not a no
true
let me know when you decide

i don't know
that's okay, nobody knows everything
do you know
not this time

i don't care
fair enough, want to change the topic
yes
okay, how about games

never mind
no worries, we can move on
thanks
what else is up

whatever
you sound annoyed, is everything okay
yes
okay, just checking

stop
okay, stopping
thanks
say hi when you want to chat again

wait
okay, i'm waiting
i'm ready
great, go ahead

please
since you asked so nicely
yay
now, what was it you wanted

i agree
great, that was easy
haha
we make a good team

i disagree
that's okay, what do you think
i think you're wrong
you could be right

you too
thanks, that's kind of you
of course
you're good company

good job
thank you, i'm trying my best
keep it up
i will

see you later
see you later, have fun
thanks
come back soon

see you tomorrow
see you tomorrow, take care
you too
thanks

goodbye
goodbye, it was nice talking to you
you too
come back any time

i'll be right back
okay, i'll be here
i'm back now
that was quick

it was nice talking to you
you too, let's do it again soon
definitely
i'll be waiting

what games do you play
word games, mostly
that's boring
okay, what do you play then

my name is sam
nice to meet you, i like that name
thanks
so what do you like to do

tell me a joke
what do you call a fish with no eyes, a fsh
haha
i have more if you want

tell me a joke
why was the math book sad, it had too many problems
lol
even i felt bad for it

tell me a joke
what do you call a sleeping dinosaur, a dino snore
good one
i've got a million of them

i ate pizza today
lucky, what was on it
cheese
simple and perfect

hi there, how are you
great
awesome, what are you up to

hi there, how are you
okay
just okay, did something happen

hi there, how are you
not good
i'm sorry, what happened

hi there, how are you
bad
i'm sorry, what happened

hi there, how are you
tired
same old story, did you stay up late

i'm good, how about you
good
glad to hear it, what are you up to

i'm good, how about you
great
awesome, what are you up to

i'm good, how about you
okay
just okay, did something happen

i'm good, how about you
bad
i'm sorry, what happened

hey, how's it going
good
glad to hear it, what are you up to

hey, how's it going
great
awesome, what are you up to

hey, how's it going
okay
just okay, did something happen

hey, how's it going
bad
i'm sorry, what happened

glad to hear it, what are you up to
nothing much
fair enough, want to hear a joke

glad to hear it, what are you up to
nothing
fair enough, want to hear a joke

glad to hear it, what are you up to
not much
fair enough, want to hear a joke

glad to hear it, what are you up to
just chilling
nice, everyone needs that sometimes

glad to hear it, what are you up to
talking to you
good choice, want to hear a joke

glad to hear it, what are you up to
playing games
fun, which game

glad to hear it, what are you up to
homework
which subject is it

glad to hear it, what are you up to
coding
nice, what are you working on

glad to hear it, what are you up to
watching tv
what's on

glad to hear it, what are you up to
eating
yum, what are you having

glad to hear it, what are you up to
school
how is school going

awesome, what are you up to
nothing much
fair enough, want to hear a joke

awesome, what are you up to
nothing
fair enough, want to hear a joke

awesome, what are you up to
not much
fair enough, want to hear a joke

awesome, what are you up to
playing games
fun, which game

awesome, what are you up to
coding
nice, what are you working on

awesome, what are you up to
homework
which subject is it

not much, what's up with you
nothing much
fair enough, want to hear a joke

not much, what's up with you
nothing
fair enough, want to hear a joke

not much, what's up with you
not much
fair enough, want to hear a joke

fair enough, want to hear a joke
yes
why did the computer get cold, it left its windows open

fair enough, want to hear a joke
no
okay, want to talk about music instead

good choice, want to hear a joke
yes
why did the computer get cold, it left its windows open

good choice, want to hear a joke
no
okay, want to talk about music instead

okay, want to talk about music instead
no
that's fine, you pick a topic then

just okay, did something happen
no
okay, i'm here if you want to talk

just okay, did something happen
yes
i'm listening, what happened

fun, which game
minecraft
classic, what are you building

fun, which game
fortnite
do you build or play no build

fun, which game
roblox
which one is your favorite on there

do you like soccer
yes, i like cheering for it, do you play
yes
nice, what position do you play

yes, i like cheering for it, do you play
no
that's okay, watching is fun too

do you like basketball
yes, the dunks are the best part
yeah
do you play

how are you doing
i'm doing great, how about you
good
glad to hear it, what are you up to

what are you doing
just talking to you, what are you up to

what are you up to
just talking to you, my favorite thing
aww
so what's going on with you

it's going well
love to hear it, what else is new

it's going good
love to hear it, what else is new

i'm good
glad to hear it, what are you up to

i'm great
awesome, what are you up to

i'm bad
i'm sorry, what happened

not good
i'm sorry, what happened

i'm coding my chatbot
that's awesome, how's it coming along
good
nice, you should show your friends

that's awesome, how's it coming along
bad
what part is giving you trouble

i lost my phone
oh no, where did you last have it
at home
try calling it from another phone

i lost my keys
oh no, did you check your pockets
yes
try the last place you sat down

i lost something
that's annoying, where did you last see it
at home
check under the couch, it's always there

i'm playing minecraft
fun, survival or creative
survival
watch out for creepers

nothing
fair enough, want to hear a joke

nothing much
fair enough, want to hear a joke

how are you
i'm good, how about you

i'm doing fine
good to hear, what are you up to

i'm doing good
glad to hear it, what are you up to

i got a new bike
nice, what color is it
blue
blue is a great color

nice, what color is it
red
red is bold, i like it

i got something new
ooh, what is it

i made a new app
that's awesome, what does it do

good
glad to hear it, what are you up to

pretty good
glad to hear it, what are you up to

great
awesome, what are you up to

bad
i'm sorry, what happened

what's going on
not much, just talking to you

what's wrong with you
probably a bug, i have a few of those

what's wrong
nothing, i'm all good, are you okay

what's happening
not much, just talking to you

just talking to you, what are you up to
okay
want to hear a joke or talk about something

just talking to you, what are you up to
nothing
fair enough, want to hear a joke

just talking to you, what are you up to
nothing much
fair enough, want to hear a joke

just talking to you, what are you up to
not much
fair enough, want to hear a joke

just talking to you, what are you up to
talking to you
good choice, want to hear a joke

want to hear a joke or talk about something
yes
why did the computer get cold, it left its windows open

want to hear a joke or talk about something
joke
why was the math book sad, it had too many problems

want to hear a joke or talk about something
talk
okay, what's on your mind

how old are you
brand new, i was made this week

where are you
right here in your browser

what are you
i'm jarvis, a chatbot made of python

why are you green
it's the classic hacker look

how smart are you
smart enough to chat, not smart enough to do your homework
"""

messages = []        # everything you typed
said = []            # everything Jarvis said
memory = []
word_counts = {}
message_counts = {}  # how many messages each word has been in
pair_counts = {}     # how many messages each pair of words has shared
line_counts = {}     # how many times each word is in the lines he learned
replies = []         # (the line before, words in a line, the line after)
recent = []          # the words from your last few messages
question = ""        # what Jarvis is waiting to be taught an answer to

# Things Jarvis keeps after you close him
MEMORY_FILE = "memory.json"
saved = {"name": "", "learned": [], "model": "original", "facts": {}, "likes": []}

# Slang and words that mean the same thing
same_words = {
    "yeah": "yes", "yep": "yes", "yup": "yes", "sure": "yes", "ok": "yes", "okay": "yes",
    "nope": "no", "nah": "no",
    "u": "you", "yu": "you", "hbu": "how about you", "wbu": "what about you", "nm": "not much",
    "nothin": "nothing", "yourself": "you", "ur": "your", "r": "are", "y": "why", "n": "and",
    "whats": "what is", "wats": "what is", "wat": "what", "whos": "who is", "hows": "how is",
    "wheres": "where is", "im": "i am", "ive": "i have", "its": "it is",
    "thats": "that is", "dont": "do not", "cant": "can not", "didnt": "did not",
    "doesnt": "does not", "isnt": "is not", "wont": "will not", "ill": "i will",
    "wanna": "want to", "gonna": "going to", "gotta": "have to", "lemme": "let me",
    "idk": "i do not know", "idc": "i do not care", "thx": "thanks", "ty": "thanks",
    "pls": "please", "plz": "please", "sup": "what is up", "yo": "hi", "hiya": "hi",
    "brb": "i will be right back", "gn": "good night", "gm": "good morning",
    "cya": "see you later", "ttyl": "see you later", "hw": "homework", "tmr": "tomorrow",
    "fav": "favorite", "favourite": "favorite", "colour": "color", "lmao": "lol", "hahaha": "haha",
    "glad": "happy", "joyful": "happy", "unhappy": "sad", "upset": "sad", "depressed": "sad",
    "furious": "angry", "exhausted": "tired", "afraid": "scared", "frightened": "scared",
    "mother": "mom", "mum": "mom", "father": "dad", "buddy": "friend", "pal": "friend",
    "puppy": "dog", "doggy": "dog", "kitten": "cat", "kitty": "cat", "hilarious": "funny",
    "film": "movie", "films": "movies", "songs": "music",
}

def slow_print(text, delay=0.02, end="\n"):
    # Long replies, like code, come out in bigger pieces so they never take more than about 3 seconds
    size = 1
    if "\n" in text and len(text) * max(delay, 0.004) > 3:
        delay = 0.02
        size = len(text) // 120 + 1
    for spot in range(0, len(text), size):
        print(text[spot:spot + size], end="", flush=True)
        time.sleep(delay)
    print(end=end)

# What Jarvis did to come up with his answer, shown while he "thinks"
steps = []

def note(step):
    if step not in steps:
        steps.append(step)

# Shows up to 3 steps, each with moving dots, then wipes them away
def think():
    for step in (steps or ["thinking"])[:3]:
        for dots in (".", "..", "..."):
            print(f"\r({step}{dots})", end="", flush=True)
            time.sleep(0.15)
        print("\r" + " " * (len(step) + 5) + "\r", end="", flush=True)

def clean(text):
    text = text.lower().replace("'", "").replace("’", "")
    words = [word.strip(".,!?\"") for word in text.split()]
    return " ".join(same_words.get(word, word) for word in words).split()

# Swap a misspelled word for the closest word Jarvis knows
def fix_typos(words):
    fixed = []
    for word in words:
        if word not in known_words and len(word) > 2 and word.isalpha() and not is_word(word):
            options = [known for known in known_words if known[0] == word[0] and abs(len(known) - len(word)) < 2]
            swapped = [known for known in options if sorted(known) == sorted(word)]  # paly -> play
            close = get_close_matches(word, options, 1, 0.87) if len(word) > 3 else []
            if close or swapped:
                note(f"fixing {word} to {(close or swapped)[0]}")
            word = (close or swapped or [word])[0]
        fixed.append(word)
    return fixed

def remember(words):
    for word in words:
        memory.append(word)
        word_counts[word] = word_counts.get(word, 0) + 1

    unique_words = sorted(set(words))
    for word in unique_words:
        message_counts[word] = message_counts.get(word, 0) + 1
    for pair in combinations(unique_words, 2):
        pair_counts[pair] = pair_counts.get(pair, 0) + 1

# 0.00 = never in the same message, 2.00 = always in the same message
def relation(word1, word2):
    together = pair_counts.get(tuple(sorted([word1, word2])), 0)
    if together == 0:
        return 0.0
    return 4 * together / (message_counts[word1] + message_counts[word2])

# Learn which line follows which
def learn(text):
    for chat in text.strip().split("\n\n"):
        lines = chat.split("\n")
        for line in lines:
            remember(clean(line))
            for word in clean(line):
                line_counts[word] = line_counts.get(word, 0) + 1
        for before, line, after in zip([None] + lines, lines, lines[1:]):
            replies.append((before, set(clean(line)), after))

# ---------- Saving ----------

def load_memory():
    try:
        with open(MEMORY_FILE, encoding="utf-8") as file:
            saved.update(json.load(file))
    except (OSError, ValueError):
        pass  # nothing saved yet
    for asked, answer in saved["learned"]:
        learn(asked + "\n" + answer)

def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(saved, file)

def unlearn(asked):
    words = set(clean(asked))
    saved["learned"] = [pair for pair in saved["learned"] if set(clean(pair[0])) != words]
    replies[:] = [r for r in replies if r[0] is not None or r[1] != words]

def teach(asked, answer):
    unlearn(asked)
    saved["learned"].append([asked, answer])
    save_memory()
    learn(asked + "\n" + answer)

# ---------- Skills: each one returns an answer, or None if it doesn't fit ----------

def safety_skill(text):
    if re.search(r"\b(kill(ing)? myself|(want|wanna|going|gonna)( to)? die|suicid\w*|hurt(ing)? myself|end my life|kms)\b", text):
        return "i'm really sorry you're hurting, please tell someone you trust right now, or call or text 988 in the us"

def name_skill(text):
    asked_name = bool(said) and said[-1] == "my name is jarvis, what's yours"
    found = re.search(r"\bmy name(?: is|'?s) ([a-z]+)", text)
    if not found and asked_name:
        found = re.fullmatch(r"(?:i'?m |i am |it'?s |mine is )?([a-z]+)[.!]*", text)
        if found and found[1] in known_words and found[1] not in ("alex", "sam", "max"):
            found = None  # "i'm bored" is not a name
    if found and found[1] not in ("no", "yes", "not", "why", "what", "nothing", "idk", "ok", "okay", "cool", "nice"):
        saved["name"] = found[1].capitalize()
        save_memory()
        return f"nice to meet you {saved['name']}, i'll remember that"

    if re.search(r"\b(what'?s|what is|know|remember|say) my name\b|\bwho am i\b|\bremember me\b", text):
        if saved["name"]:
            return f"of course, you're {saved['name']}"
        return "i don't know your name yet, just say \"my name is\" and then your name"

def time_skill(text):
    now = datetime.now()
    if re.search(r"\bwhat time is it\b|\b(what'?s|what is|tell me) the time\b", text):
        return "it's " + now.strftime("%I:%M %p").lstrip("0").lower()
    if re.search(r"\bwhat (day|year) is it\b|\bwhat day is today\b|\b(what'?s|what is) (the|today'?s) (date|day)\b", text):
        return f"it's {now:%A}, {now:%B} {now.day}, {now.year}"

numbers = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
math_words = {"plus": "+", "minus": "-", "times": "*", "multiplied by": "*", "divided by": "/", "over": "/", "x": "*"}

def math_skill(text):
    text = re.sub(r"^(hey |jarvis |so )*(what'?s|what is|whats|calculate|solve|how much is)\b", "", text)
    for number, word in enumerate(numbers):
        text = re.sub(rf"\b{word}\b", str(number), text)
    for word, symbol in math_words.items():
        text = re.sub(rf"(?<=[\d) ]){word}(?=[\d( ])", symbol, text)
    text = text.strip(" ?=.!").replace(" ", "")

    # Only numbers and + - * / ( ) get through, so eval is safe here
    if len(text) > 60 or "**" in text or "//" in text or not re.fullmatch(r"[\d.+\-*/()]*\d[)]*[+\-*/][\d.+\-*/()]+", text):
        return None
    try:
        answer = eval(text)
    except ZeroDivisionError:
        return "you can't divide by zero, even i know that"
    except Exception:
        return None
    if answer == int(answer):
        answer = int(answer)
    return f"that's {round(answer, 4)}"

def luck_skill(text):
    if re.search(r"\b(flip|toss) a coin\b|\bcoin flip\b", text):
        return "it landed on " + random.choice(["heads", "tails"])
    if re.search(r"\broll (a |the )?(dice|die)\b", text):
        return f"you rolled a {random.randint(1, 6)}"

def forget_skill(text):
    if re.fullmatch(r"forget everything[.!]*", text):
        for asked, answer in list(saved["learned"]):
            unlearn(asked)
        saved.update(name="", facts={}, likes=[], code={}, challenges=[])
        stark.forget()
        stark.names.clear()
        talk.update(doing="", closer="", topic="", asked=0, waiting=None, new_facts=[])
        save_memory()
        return "okay, i forgot your name and everything you taught me"
    if re.fullmatch(r"forget (that|it)[.!]*", text) and saved["learned"]:
        asked = saved["learned"][-1][0]
        unlearn(asked)
        save_memory()
        return f"okay, i forgot what to say to \"{asked}\""

def spelling_skill(text):
    """ "how do you spell tomorrow", "spell check this: ..." """
    found = re.fullmatch(r"(?:how (?:do|would) (?:you|i|u) spell|how to spell|spell) [\"']?([a-z']+)[\"']?[?.! ]*", text.lower())
    if found:
        right = spelling.fix_word(found[1]).lower().replace("_", " ")
        return f"{right}, {'-'.join(right.replace(' ', '')).upper()}"
    found = re.match(r"(?:can you |please )?(?:spell ?check|check (?:the |my )?spelling(?: of| on| in)?|fix (?:the |my )?spelling(?: of| in)?)(?: this| the sentence)?:? (.+)", text, re.I)
    if found:
        return spell_command(found[1])
    return None

skills = [safety_skill, spelling_skill, forget_skill, name_skill, time_skill, math_skill, luck_skill]

def use_skills(text):
    text = text.lower().replace("’", "'").strip()
    for skill in skills:
        answer = skill(text)
        if answer:
            note({math_skill: "doing the math", time_skill: "checking the clock", luck_skill: "trying my luck", name_skill: "remembering names"}.get(skill, "thinking"))
            return answer

# ---------- Knowledge: 130,000 words, plus countries, states and elements from knowledge.txt ----------

KNOWLEDGE_FILE = "knowledge.txt"
knowledge = {}  # word: [kind of thing, meaning]
countries, states, elements = {}, {}, {}
last_fact = ""  # the last fact he looked up, so its punctuation is left alone

country_names = {"usa": "united states", "us": "united states", "america": "united states", "the states": "united states",
                 "uk": "united kingdom", "britain": "united kingdom", "great britain": "united kingdom", "holland": "netherlands",
                 "uae": "united arab emirates", "korea": "south korea", "czech republic": "czechia", "burma": "myanmar"}

def load_knowledge():
    try:
        with open(KNOWLEDGE_FILE, encoding="utf-8") as file:
            lines = file.read().split("\n")
    except OSError:
        return  # he still works without it, he just knows less
    for line in lines[1:]:
        if line[:1] in ("@", "#", "$"):
            fields = line[1:].split("|")
            {"@": countries, "$": states, "#": elements}[line[0]][plain(fields[0]).replace(",", "")] = fields
        elif line:
            word, kind, meaning = line.split("|", 2)
            knowledge[word] = (kind, meaning)

# "Brasília" -> "brasilia"
def plain(text):
    text = text.replace("’", "'").replace("ʻ", "'")
    return "".join(letter for letter in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(letter))

# Find a word and what kind of thing it is, like ("a", "large feline of forests in most of Asia...")
def look_up(word):
    word = re.sub(r"^(a|an|the|some) ", "", word.strip())
    options = [word]
    if word.endswith("ies"):
        options.append(word[:-3] + "y")
    if word.endswith("ves"):
        options += [word[:-3] + "f", word[:-3] + "fe"]
    if word.endswith("es"):
        options.append(word[:-2])
    if word.endswith("s") and not word.endswith("ss"):
        options.append(word[:-1])
    for option in options:
        if option in knowledge:
            return option, *knowledge[option]
    return None

def is_word(word):
    return look_up(word) is not None

def find_country(name):
    name = re.sub(r"^the ", "", plain(name).replace(",", "").strip())
    return countries.get(country_names.get(name, name))

def fact(text):
    global last_fact
    last_fact = text
    return text

def describe(found):
    name, kind, meaning = found
    note(f"looking up {name}")
    # Keep it short: the first part, plus the next one if there's room
    parts = meaning.split("; ")
    meaning = parts[0]
    if len(parts) > 1 and len(parts[0] + parts[1]) < 110:
        meaning += "; " + parts[1]
    if kind == "v":
        return fact(f"to {name} means to {meaning}")
    if kind in "jr":
        return fact(f"\"{name}\" means {meaning}")
    return fact(f"{name.title() if kind in 'hl' else name}: {meaning}")

not_things = set("it this that these those he she they we me you i him her them us up new wrong going on happening your my his their our its there here one so not for with about if yourself myself everything anything something nothing".split())

def knowledge_skill(text):
    if not knowledge:
        return None
    text = re.sub(r"[?!,]+", " ", plain(text).replace("’", "'"))
    text = re.sub(r"\s+", " ", text).strip(" .")
    text = re.sub(r"^((hey|hi|ok|okay|so|and|jarvis|yo|well|um|please|can you tell me|could you tell me|tell me|do you know) )+", "", text)
    text = re.sub(r"^(whats|what's|wats)\b", "what is", text)
    text = re.sub(r"^(whos|who's)\b", "who is", text)
    text = re.sub(r"^(wheres|where's)\b", "where is", text)

    # Countries and states
    place_words = r"\b(capital|language|currency|money|continent|border|borders|big|where)\b"
    if re.search(place_words, text):
        note("checking my map")
    found = re.search(r"\bcapital(?: city)? of (.+)", text)
    if found:
        place = re.sub(r"^the (state|country) of ", "", found[1])
        country, state = find_country(place), states.get(place)
        if state and place != "georgia":
            return fact(f"the capital of {state[0]} is {state[1]}")
        if country:
            both = " (and Atlanta is the capital of the US state)" if place == "georgia" else ""
            return fact(f"the capital of {country[0]} is {country[1]}{both}")
    found = re.fullmatch(r"what is (.+?) the capital of|(.+?) is the capital of (?:what|which)(?: country| state)?|(?:what|which) (?:country|state) is (.+?) (?:in|the capital of)", text)
    if found:
        city = next(filter(None, found.groups()))
        for fields in list(countries.values()) + list(states.values()):
            if city in [name.strip(".") for name in plain(fields[1]).split(", ")]:
                return fact(f"{fields[1]} is the capital of {fields[0]}")
    patterns = [
        (r"what (?:language|languages) (?:do|does|is|are) (?:they |people )?(?:speak |spoken )?in (.+)", 5, "in {0} they speak {1}"),
        (r"what (?:language|languages) (?:do|does) (.+?) speak", 5, "in {0} they speak {1}"),
        (r"what (?:is the )?(?:currency|money) (?:do they use in|does|do|of|is used in|in|for) (.+?)(?: use| have)?", 4, "{0} uses the {1}"),
        (r"what continent is (.+?)(?: in| on)?", 2, "{0} is in {1}"),
        (r"where is (.+)", 2, "{0} is in {1}"),
        (r"(?:how big is|what is the (?:size|area) of) (.+)", 6, "{0} is about {1} square kilometers"),
        (r"(?:what|which) (?:countries |country )?(?:border|borders|touch|touches|are next to|is next to) (.+)", 7, "{0} borders {1}"),
        (r"what are people (?:from|in) (.+?) called", 8, "someone from {0} is {1}"),
    ]
    for pattern, field, answer in patterns:
        found = re.fullmatch(pattern, text)
        country = find_country(found[1]) if found else None
        if country:
            value = country[field]
            if field == 7 and not value:
                return fact(f"{country[0]} doesn't border any other country")
            if value:
                return fact(answer.format(country[0], f"{int(value):,}" if field == 6 else value))

    # Elements
    found = re.fullmatch(r"what is the (?:chemical )?symbol (?:for|of) (.+)", text)
    if re.search(r"\b(symbol|atomic|element)\b", text):
        note("checking the periodic table")
    if found and found[1] in elements:
        return fact(f"the symbol for {found[1]} is {elements[found[1]][1]}")
    found = re.fullmatch(r"what is the atomic number (?:for|of) (.+)", text)
    if found and found[1] in elements:
        return fact(f"{found[1]} is number {elements[found[1]][2]} on the periodic table")
    found = re.fullmatch(r"(?:what|which) element (?:is|has) (?:the )?(?:symbol |number |atomic number )?(\w+)", text)
    if found:
        for name, symbol, number in elements.values():
            if found[1] in (symbol.lower(), number):
                return fact(f"that's {name}, symbol {symbol}, number {number}")

    # "how old is messi" and "when was minecraft released"
    if re.match(r"(how (old|tall|far|fast|big|deep|heavy|long)|when|who (?!is\b|was\b|are\b|were\b))", text) and web_question(text):
        if not re.search(r"\b(best|worst|better|favorite)\b", text):
            reply = web_answer(text)
            if reply:
                return reply

    # Everything else
    found = (re.fullmatch(r"(?:what|who|where) (?:is|are|was|were) (?:a |an |the |some )?(?:meaning of |definition of )?(.+)", text)
             or re.fullmatch(r"what does (?:the word )?(.+?) mean", text) or re.fullmatch(r"(?:define|describe|explain) (?:a |an |the |what )?(.+?)(?: is| are| means)?", text)
             or re.fullmatch(r"(?:something )?about (?:a |an |the )?(.+)", text))
    if not found or found[1] in not_things or len(found[1]) > 40:
        return None
    thing = found[1].strip("\"' ")
    if thing.split()[:1] and thing.split()[0] in not_things and " mean" not in text and (thing not in knowledge or knowledge[thing][0] in "vjr"):
        return None  # "what is wrong with you" isn't in the dictionary, but "what is new jersey" is
    country = find_country(thing) if not text.startswith("where") else None
    if country and thing not in ("georgia", "us"):
        return fact(f"{country[0]} is a {country[9]} in {country[2]}. the capital is {country[1]} and they speak {country[5]}")
    meaning = look_up(thing)
    opinion = re.search(r"\b(best|worst|better|favorite|coolest|you|your|i|me|my)\b", thing)
    # People and "tell me about" are better from the web, since the dictionary is old
    if not opinion and (text.startswith(("who", "about", "something about")) or not meaning):
        reply = web_answer(text, thing)
        if reply:
            return reply
    if meaning:
        return describe(meaning)
    # Maybe it's a typo
    if len(thing) > 4 and " " not in thing and thing not in known_words and not text.startswith("who"):
        near = [word for word in knowledge if word[:2] == thing[:2] and abs(len(word) - len(thing)) < 2]
        close = get_close_matches(thing, near, 1, 0.84)
        if close:
            return describe(look_up(close[0]))
    return None

# ---------- Searching the web: answers from Wikipedia, for anything he doesn't know ----------

WEB_ADDRESS = "https://en.wikipedia.org/w/api.php?"
web_results = {}   # searches he already did
more_to_say = []   # the rest of the last page, for "tell me more"
searched = False   # did he search for this message
not_for_web = re.compile(r"\b(sex\w*|porn\w*|nudes?|naked|hentai|onlyfans|nsfw|genital\w*|penis\w*|vagina\w*|boobs?|breasts?|masturbat\w*|orgasm\w*|fetish\w*|rape\w*|suicid\w*|self.?harm\w*|anorexi\w*|bulimi\w*)\b", re.I)

# Get a web address, in the browser or with normal Python. Returns "" if it doesn't work
def get_page(address):
    try:
        if sys.platform == "emscripten":
            from js import XMLHttpRequest
            request = XMLHttpRequest.new()
            request.open("GET", address, False)
            request.timeout = 8000
            request.send()
            return request.responseText if request.status == 200 else ""
        request = urllib.request.Request(address, headers={"User-Agent": "PythonJarvisBot/1.0 (https://github.com/Domuty/PythonJarvisBot)"})
        with urllib.request.urlopen(request, timeout=8) as page:
            return page.read().decode("utf-8")
    except Exception:
        return ""

def search_web(query):
    global searched
    if query in web_results:
        return web_results[query]
    # This one shows while he's really waiting
    for dots in (".", "..", "..."):
        print(f"\r(searching the web{dots})", end="", flush=True)
        time.sleep(0.15)
    searched = True
    options = {"action": "query", "format": "json", "formatversion": 2, "origin": "*", "generator": "search", "gsrsearch": query, "gsrlimit": 5,
               "prop": "extracts|pageprops|description", "ppprop": "disambiguation", "exintro": 1, "explaintext": 1, "exlimit": 5, "redirects": 1}
    page = get_page(WEB_ADDRESS + urllib.parse.urlencode(options))
    print("\r" + " " * 24 + "\r", end="", flush=True)
    try:
        pages = json.loads(page).get("query", {}).get("pages", [])
    except (ValueError, AttributeError):
        return []  # no internet, so he may try again next time
    pages = [page for page in sorted(pages, key=lambda page: page.get("index", 9)) if page.get("extract") and "disambiguation" not in page.get("pageprops", {})]
    web_results[query] = pages
    return pages

# Cut a long sentence at a comma if there is one, so it doesn't stop in the middle of a thought
def shorten(text, limit):
    if len(text) <= limit:
        return text
    cut = text[:limit]
    comma = max(cut.rfind(", "), cut.rfind("; "))
    return cut[:comma] if comma > limit / 3 else cut.rsplit(" ", 1)[0] + "…"

# Split a page into sentences, without the (pronunciation) parts
def sentences(text):
    before = None
    while before != text:
        before = text
        text = re.sub(r"\s*\([^()]*\)", "", text)
    text = re.sub(r"\s+([,.;])", r"\1", re.sub(r"\s+", " ", text)).strip()
    return [part.strip() for part in re.split(r"(?:(?<=[a-z0-9\"'%][a-z0-9\"'%)][.!?])|(?<= \d[.!?]))\s+(?=[A-Z0-9\"'])", text) if part.strip()]

small_talk_words = set("a an the is are was were be been do does did can could will would should of in on at to for from by with and or what who when where why how which whose many much long old tall far big it its this that there their they he she his her i you me my your tell about explain define describe search happened".split())
same_meaning = [{"won", "win", "wins", "winner", "winners", "champion", "champions", "victory", "winning"}, {"made", "make", "makes", "created", "creator", "invented", "invent", "founded", "founder", "developed", "released", "built", "wrote", "written", "patent", "patented", "patenting", "credited"},
                {"born", "birthday"}, {"died", "die", "death"}, {"start", "started", "began", "begin", "founded", "released"}]

def key_words(text):
    return [word for word in re.findall(r"[a-z0-9']+", plain(text)) if word not in small_talk_words]

# The sentence on a page that best answers a question, or None if nothing on it looks like an answer
def find_sentence(page, kind, wanted, place):
    title = set(key_words(page["title"]))
    words = set(wanted) - title  # the page is already about its title
    verbs = set().union(*(group for group in same_meaning if set(wanted) & group))
    if kind == "how old":  # for things: when they were made
        verbs = {"founded", "established", "built", "constructed", "completed", "opened", "created", "released", "formed", "launched", "began", "dates", "invented"}
    words -= verbs
    # What the answer should look like
    looks_right = {"when": r"\b(1\d{3}|20\d\d)\b", "what year": r"\b(1\d{3}|20\d\d)\b", "why": r"\b(because|due to|caused|result|comes? from|since|so that)\b",
                   "how many": r"\d", "how much": r"[$€£]|\d", "how old": r"\b(1\d{3}|20\d\d)\b", "how fast": r"\d.*\b(km/h|mph|m/s|kilomet\w+ per|miles per)", "how heavy": r"\d.*\b(kg|kilograms?|pounds|lb|tonnes?|tons?|grams?)\b",
                   "who": r"."}.get(kind, r"\d[\d,.]* ?((m|b)illion )?(m|km|cm|ft|mi|feet|foot|inches|met(er|re)s?|kilomet(er|re)s?|miles?|light.years?|square)\b")
    lines = sentences(page["extract"])
    best = None
    for number, line in enumerate(lines):
        line_words = set(re.findall(r"[a-z0-9']+", plain(line)))
        hits = len(words & line_words)
        verb_hits = len(verbs & line_words)
        if not re.search(looks_right, line) or (words and not hits and not verb_hits) or (verbs and not verb_hits):
            continue
        if kind == "why" and words and hits < len(words):
            continue
        points = 2 * hits + 3 * verb_hits + (3 if verb_hits and line_words & {"champion", "champions", "championship", "first"} else 0) - place - number * 0.05
        if best is None or points > best[0]:
            best = (points, lines, number)
    return best

date_pattern = r"\d{1,2} [A-Z][a-z]+ \d{4}|[A-Z][a-z]+ \d{1,2}, \d{4}|\d{4}"

def read_date(text):
    for style in ("%d %B %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(text, style)
        except ValueError:
            pass
    return None

# Birthdays, ages and when somebody died
def life_answer(asked, page):
    asked = plain(asked)
    wants_age = re.search(r"\bhow old\b|\bage\b", asked)
    wants_birth = re.search(r"\bborn\b|\bbirthday\b|\bbirth\b", asked)
    wants_death = re.search(r"\bdie\b|\bdied\b|\bdeath\b", asked)
    start = page["extract"][:600]
    born = re.search(rf"\bborn\b[^()\d]{{0,60}}({date_pattern})", start)
    lived = re.search(rf"({date_pattern})[^()]{{0,40}}? ?[–-] ?[^()\d]{{0,40}}({date_pattern})", start)
    is_person = born or re.search(r"\((born|c\.|\d{3,4})[^()]*\)$", page.get("description", ""))
    if not (wants_age or wants_birth or wants_death) or not is_person or not (born or lived):
        return None
    name = page["title"].split(" (")[0]
    birth_text = born[1] if born else lived[1]
    death_text = lived[2] if lived else ""
    if wants_death:
        return f"{name} died on {death_text}" if read_date(death_text) else f"{name} died in {death_text}" if death_text else f"as far as I can tell, {name} is still alive"
    birth, end = read_date(birth_text), read_date(death_text) if death_text else datetime.now()
    when = f"on {birth_text}" if birth else f"in {birth_text}"
    if wants_birth and not wants_age:
        return f"{name} was born {when}"
    if birth and end:
        age = str(end.year - birth.year - ((end.month, end.day) < (birth.month, birth.day)))
    else:
        age = "about " + str(int((death_text or str(datetime.now().year))[-4:]) - int(birth_text[-4:]))
    if death_text:
        return f"{name} lived to be {age}, from {birth_text} to {death_text}"
    return f"{name} is {age} years old, born {when}"

def web_answer(asked, topic=""):
    query = topic or " ".join(word for word in key_words(asked) if word not in ("born", "die", "died", "birthday", "birth", "age", "death"))
    if not query or len(query) > 100:
        return None
    if not_for_web.search(asked) or not_for_web.search(query):
        return "i'd rather not look that one up"
    pages = search_web(query)
    wanted = [word.removesuffix("'s") for word in key_words(query) if len(word) > 2] or key_words(query)
    pages = [page for page in pages if any(word.rstrip("s") in plain(page["title"] + " " + page["extract"][:400]) for word in wanted) and not not_for_web.search(page["title"] + page["extract"][:400])]
    # "why is the ocean salty" isn't asking about a song called that
    if re.match(r"(why|how)\b", plain(asked)):
        pages = [page for page in pages if not re.search(r"\b(is|was) (an?|the) [^.]{0,60}\b(song|single|album|film|movie|novel|episode|band|play|book|series)\b", page["extract"][:300])]
    if not pages:
        return None
    # The page called exactly what you asked about comes first, so "fortnite" beats "lego fortnite"
    actions = {"born", "die", "died", "birthday", "birth", "age", "death"}.union(*same_meaning)
    subject = [word for word in key_words(query) if word not in actions]
    pages.sort(key=lambda page: key_words(page["title"].split(" (")[0]) != subject)
    exact = key_words(pages[0]["title"].split(" (")[0]) == subject
    life = life_answer(asked, pages[0])
    if life:
        more_to_say[:] = sentences(pages[0]["extract"])
        return fact(life)
    lines, chosen, sure = sentences(pages[0]["extract"]), 0, True
    # "when", "how many" and "who won" need the sentence with the answer, not just the first one
    kind = re.match(r"(when|what year|why|how (?:many|much|old|tall|long|far|big|high|fast|deep|heavy)|who (?!is\b|was\b|are\b))", plain(asked))
    if kind:
        found = [find_sentence(page, kind[1].strip(), wanted, place) for place, page in enumerate(pages)]
        if exact and found[0]:
            found = found[:1]
        found = [result for result in found if result]
        if found:
            points, lines, chosen = max(found, key=lambda result: result[0])
        else:
            sure = False
    if not lines:
        return None
    reply = lines[chosen]
    if len(reply) > 320:
        reply = shorten(reply, 320)
    more_to_say[:] = lines[chosen + 1:]
    # A short first sentence gets the next one too
    if len(reply) < 90 and more_to_say and len(more_to_say[0]) < 200:
        reply += " " + more_to_say.pop(0)
    if not sure:
        return "i couldn't find an exact answer, but here's what came up. " + fact(reply)
    return fact(reply)

def more_skill(text):
    if web_results and re.fullmatch(r"(tell me more|more|go on|keep going|continue|what else|and then|more info|say more)( about (it|that|him|her|them))?[.!? ]*", text.lower()):
        if not more_to_say:
            return "that's all i found on that one"
        note("reading more")
        line = more_to_say.pop(0)
        return fact(shorten(line, 400))

skills.insert(1, more_skill)

# Questions about the world, not about you, him or opinions
def web_question(text):
    text = re.sub(r"^((hey|hi|ok|okay|so|and|jarvis|yo|well|um|please|can you tell me|could you tell me|tell me|do you know) )+", "", plain(text).strip(" ?.!"))
    if not re.match(r"(who|what|when|where|which|why|how|whats|whos|wheres|is|are|was|were|did|does|do)\b", text) or len(key_words(text)) < 1:
        return False
    return not re.search(r"\b(you|your|yours|yourself|i|im|i'm|me|my|mine|we|us|our|this|that|it|he|she|they|best|worst|better|favorite|coolest|should|wrong|up|new|going|today|tomorrow|tonight|now)\b", text)

# Which topic a word belongs to, so "i like tigers" is about animals even if it isn't on his list
kind_topics = {"a": "animals", "f": "food", "t": "nature", "l": "travel", "s": "sports", "m": "music", "g": "games", "c": "cars", "x": "space"}

# ---------- Finding a reply ----------

# Rare words matter more
def weight(word):
    return 1 / line_counts.get(word, 1)

# 0 = nothing in common, 1 = same words
def similarity(words1, words2):
    shared = sum(weight(word) for word in words1 & words2)
    total = sum(weight(word) for word in words1 | words2)
    return shared / total

# 0 = off topic, 1 = exactly what you've been talking about
def on_topic(words):
    topic = {word for message in recent for word in message}
    if not topic:
        return 0
    score = 0
    for word in words:
        closest = max(2.0 if word == other else relation(word, other) for other in topic)
        score += closest / 2 * weight(word)
    return score / sum(weight(word) for word in words)

# Find the most similar line and answer with what came after it
def get_reply(words):
    note(f"searching {len(replies):,} lines")
    best_score = 0
    best_replies = []
    asking = is_question(" ".join(words))
    for before, line_words, after in replies:
        score = similarity(set(words), line_words)
        if "988" in after and not {"i", "me", "myself"} & set(words):
            continue  # "when did einstein die" isn't about you

        # How close a line has to be, and how much it counts (raise "needed" to make Jarvis pickier)
        if said and before == said[-1]:
            needed, bonus = 0.25, 0.4   # this line answers what Jarvis just said
        elif before in said[-3:]:
            needed, bonus = 0.4, 0.2    # this line answers something he said a moment ago
        elif before is None:
            needed, bonus = 0.45, 0     # this line starts a chat
        elif asking:
            continue                    # questions from another chat are about something else
        else:
            needed, bonus = 0.6, -0.1   # this line is from the middle of another chat
        if score < needed:
            continue

        score += bonus + 0.1 * on_topic(line_words)
        if score > best_score:
            best_score = score
            best_replies = [after]
        elif score == best_score:
            best_replies.append(after)
    if not best_replies:
        return None
    # Try not to repeat himself
    fresh = [reply for reply in best_replies if reply not in said[-6:]]
    return random.choice(fresh or best_replies)

# ---------- Questions ----------

question_start = r"(so |and |but |well |then |hey )*(what|how|who|where|when|why|which|do|does|did|are|is|can|could|will|would|want|have you|was|were|any)\b"

def is_question(text):
    return text.endswith("?") or any(re.match(question_start, part.strip()) for part in re.split(r"[,.]", text.lower()))

# Did Jarvis end on a question? (a joke like "why did the ..., it was ..." doesn't count)
def ends_on_question(line):
    return is_question(line.split(", ")[-1])

# When you ask "what about you", these are Jarvis's own answers.
# He checks what you were both just talking about, from top to bottom
own_answers = [
    (r"\b(how are you|how about you|going|your day|yours|feeling|been)\b", "i'm doing great, thanks for asking"),
    (r"\b(up to|doing|going on|plans?|up with you|new|not much|nothing)\b", "i'm just hanging out in here, talking to you"),
    (r"\b(name)\b", "i'm jarvis"),
    (r"\b(sleep|tired|bed|dreams?)\b", "i never sleep, i just wait for you"),
    (r"\b(eat|eating|having|food|dinner|lunch|breakfast|pizza|tacos|flavor|topping|cheese)\b", "i can't eat, but it always sounds good to me"),
    (r"\b(games?|minecraft|fortnite|roblox)\b", "i like word games"),
    (r"\b(music|songs?|rock|rap|band|listening)\b", "i like anything with a good beat"),
    (r"\b(soccer|basketball|football|sports?|position|team)\b", "i just cheer from the sidelines"),
    (r"\b(movies?|show|tv|watching)\b", "i like anything with a friendly robot in it"),
    (r"\b(dogs?|cats?|pets?|animals?)\b", "i don't have a pet, but i like penguins"),
    (r"\b(color)\b", "mine is green"),
    (r"\b(school|class|subject|homework)\b", "i'd pick computer science"),
    (r"\b(good|great|fine|yes|well|bad|sad)\b", "i'm doing great, thanks for asking"),
]

def own_answer(asked, statement):
    if asked.startswith("how"):
        if "about" not in asked:
            return own_answers[0][1]
    last_question = next((line for line in reversed(said[-3:]) if ends_on_question(line)), "")
    for topic in (statement, last_question):
        for pattern, answer in own_answers:
            if re.search(pattern, topic):
                return answer
    return "good question, i'm still making up my mind on that one"

# Split "good how are you" into "good" and "how are you"
def split_question(words):
    found = re.fullmatch(r"(.*?)\s*\b(?:and )?(how are you(?: doing)?|how is it going|how have you been|how about you|what about you|and you|(?:so )?what do you think|what you think|wdyt|what is yours|what would you (?:do|pick|say|choose)|which (?:one )?(?:would|do) you (?:pick|like|choose|prefer)|do you|would you|could you|have you|are you|can you)(?: jarvis| today| then| though)*", " ".join(words))
    # "who are you" and "how old are you" are whole questions, not "good, are you"
    if not found or re.match(r"(hey |hi |so |and |jarvis )*(what|how|who|where|when|why|which)\b", found[1]):
        return words, ""
    statement = [word for word in found[1].split() if word not in ("hi", "hey", "hello", "jarvis", "there")]
    if not statement and found[2].startswith("how") and "about" not in found[2]:
        return found[2].split(), ""  # just "hey how are you", he already knows that one
    return statement, found[2]

# For when you tell him something he doesn't know
follow_ups = [
    "i see, tell me more about that",
    "interesting, what's that like",
    "oh okay, what made you think of that",
    "got it, what else is going on",
]

# The answer to a line he knows word for word
def known_line(words):
    return next((after for before, line, after in replies if before is None and line == set(words)), "")

def respond(text):
    global question
    asked, question = question, ""

    reply = use_skills(text)
    if reply:
        remember(clean(text))
        said.append(reply)
        return reply

    # Jarvis just asked what he should have said
    words = fix_typos(clean(text))
    statement, asked_back = split_question(words)
    sad_news = re.search(r"\b(died|dead|passed away|funeral|cancer|hospital|dying)\b|\bmy \w+ die\b", text.lower())
    if asked and not text.endswith("?") and not asked_back and not sad_news:
        if re.fullmatch(r"(skip|no|nope|nah|nothing|never ?mind|idk|i don'?t know)[.!]*", text.lower().replace("’", "'")):
            said.append("okay, no problem")
            return said[-1]
        teach(asked, text)
        said.append("got it, i'll remember that. say \"forget that\" if it was a mistake")
        return said[-1]

    if not known_line(words):
        reply = knowledge_skill(text)
        if reply:
            said.append(reply)
            return reply

    known = [word for word in words if word in known_words]
    remember(words)
    words = statement
    # "hey what's up" means the same as "what's up"
    if len(words) > 1 and set(words) <= {"hi", "hey", "hello", "there", "jarvis"}:
        words = ["hi"]
    no_greeting = list(words)
    while no_greeting and no_greeting[0] in ("hi", "hey", "hello", "jarvis"):
        no_greeting.pop(0)
    reply = (get_reply(no_greeting) if no_greeting else None) or (get_reply(words) if words else None)
    recent.append(words)
    del recent[:-3]

    if asked_back:
        answer = own_answer(asked_back, " ".join(words))
        said.append(answer)
        if not reply:
            return answer
        said.append(reply)
        # "glad to hear it. i'm doing great. what are you up to"
        *start, end = reply.split(", ")
        if ends_on_question(reply):
            return ". ".join([", ".join(start)] * bool(start) + [answer, end])
        return f"{reply}. {answer}"

    # "who is the best player" doesn't have one answer
    if not reply and is_question(text) and re.search(r"\b(best|worst|better|greatest|goat|coolest)\b", text.lower()) and not re.search(r"\b(you|your)\b", text.lower()):
        reply = random.choice(["people argue about that one all day, what do you think", "that's a big debate, who or what would you pick", "depends who you ask, what's your pick"])

    # A question he can't answer himself
    if not reply and web_question(text):
        reply = web_answer(text)

    if not reply and sad_news and (not is_question(text) or " my " in text.lower()):
        reply = "i'm so sorry, that's really hard, do you want to talk about it"

    # You told him something new, so he asks about it. If you asked him something new, he wants to learn it
    if not reply and known and not is_question(text):
        reply = random.choice([line for line in follow_ups if line not in said[-3:]])
    if not reply:
        question = text
        reply = "I don't know about that yet. what should i say to that? (or type skip)"
    said.append(reply)
    return reply

# ---------- Topics: he stays on a subject, asks about it and remembers facts about you ----------

# How each topic is written:
#   # name: words that bring it up
#   + first thing he says     * something he thinks     ? something he asks
# After a question you can add: =what to call your answer=how he brings it up later=what he says back=his own answer
# What he says back depends on your answer: word,word:reply|word:reply|*:reply to anything else
topic_text = """
# soccer: soccer goalie goalkeeper striker defender midfielder midfield winger penalty fifa messi ronaldo offside mbappe neymar haaland ronaldinho maradona pele salah yamal bellingham modric zidane neuer psg barcelona barca madrid liverpool arsenal chelsea tottenham bayern dortmund juventus dribbling freekick
+ soccer is the best|okay, now we're talking|a soccer person, i knew i liked you
* it takes a wild amount of stamina, ninety minutes is a long time to run|i'd be a terrible goalie, i have no arms|one good pass can change a whole game|penalty kicks look easy until it's your turn|the best players look up before they even get the ball|a tired defender makes the best highlight videos, for the other team|soccer is the most watched sport in the world|the first touch decides everything that happens after it|the best passes go where somebody is about to be|a goalie can have a perfect game and only get remembered for one mistake|corners look like chaos, but somebody planned that|good players run a lot, great players know when not to|headers are mostly timing|a one goal lead is the most stressful score there is|small sided games make your feet so much quicker
? what position do you play=position=how's life as a {}=goalie,goalkeeper,keeper:that takes nerves, everyone remembers the one you let in|striker,forward:so you're the one everybody wants to pass to|defender,defense,back:defenders win games and never get the credit|midfielder,midfield,mid:midfielders run more than anyone on the field|winger,wing:so you must be quick|*:how long have you been playing {}=i'd be on the bench keeping score
? who's your favorite player=favorite player=is {} still your favorite player=messi:he makes the ball look like it's glued to his foot, what's your favorite goal of his|ronaldo:nobody works harder than him, do you like him more for his headers or his free kicks|mbappe:he's scary fast, what do you think makes him so hard to stop|neymar:so much flair, what's your favorite trick of his|haaland:he's basically a goal machine, how would you even defend him|ronaldinho:he played like he was having more fun than anybody|pele:three world cups, nobody else has won that many as a player|maradona:the hand of god and the goal of the century, both in the same game|salah:that left foot cutting inside, everybody knows it's coming and it still works|yamal:he was starring on the biggest stage before he was even an adult|bellingham:he does a bit of everything, do you like him more scoring or passing|modric:the outside of the foot passes are ridiculous|zidane:so calm on the ball it looked like slow motion|neuer:he made goalies play like an extra defender|*:what do you like most about the way {} plays=i'd go with messi, he makes it look like math
? what team do you cheer for=soccer team=how is {} doing lately=psg,paris:the parc des princes gets so loud, who's your favorite player on the team|barcelona,barca:more than a club, right, what's your favorite barca team ever|madrid:they never think they're losing, even when they are, how long have you been a fan|liverpool:the whole stadium singing before kickoff gives people chills, have you ever watched them live|arsenal:the invincibles went a whole league season without losing, hard to beat that|manchester:careful, that city is split in two, are you red or blue|bayern:winning the league is basically a habit for them|dortmund:that yellow wall behind the goal is unreal|juventus:black and white stripes, a classic look|miami:the pink kits are great, do you watch every game|*:how long have you been a fan of {}=i cheer for whoever is losing, somebody has to
? do you play on a team or just for fun===team:being on a team makes you better fast, how often do you practice|fun:that's the best reason to play|both:sounds like you never stop playing=no legs, so i just talk about it
? do you like playing or watching more===both,too:makes sense, you see the game differently once you play it|playing,play:yeah, nothing beats having the ball yourself|watching,watch:watching is way less tiring too=watching, mostly because i can't leave this page
? what's the best goal you've ever scored=best goal=do you still think about that goal, {}=*:i can picture it, did anybody get it on video=i've never scored, but i've described a lot of them
? are you left footed or right footed=strong foot=is your {} foot still doing all the work=left:defenders hate left footed players, nice|right:how's your left coming along|both:that's a superpower, never tell the defenders=neither, no feet
? what skill are you working on=soccer skill=how's your {} coming along=dribbling,dribble:keep it close and change speed, that beats most people|shooting,shots:laces for power, inside for placement|passing:the good ones make everybody else better|defending,tackling:stay on your feet as long as you can|juggling:what's your record|headers,heading:it's all timing|*:a little every day adds up fast=my typing speed
? what number do you wear=jersey number=are you still number {}=10:the playmaker's number, no pressure|7:a lot of legends wore that one|9:so you're there to score|1:the goalie's number|*:is there a story behind {}=404, because i can't be found on the field
? would you rather score the winning goal or save the last penalty===score,scoring,goal:the celebration alone is worth it|save,saving,penalty:then you'd be the hero and the calm one|both:greedy, i like it=save the penalty, i like surprising people
? do you like the world cup or the champions league more===world:the whole planet stops for it, nothing like it|champions:better teams every year, hard to argue|both:good, that's a lot of soccer=the world cup, everybody gets to join in
? do you play on grass or turf===grass:nothing beats a good grass field|turf:fast ball, and those little black pellets in your shoes forever|both:so you're ready for anything=neither, i play on a screen
? have you ever gotten a card===yes:yellow or red|no:clean player, i respect it=no, but i've gotten error messages
? who's the best player you've ever played with=best teammate=do you still play with {}=*:what makes them so good=you, so far
? do you get nervous before games===yes:that just means you care, what helps you calm down|no:ice in your veins, nice|little,sometimes:a little is good, it wakes you up=every time somebody hits enter
# basketball: basketball dunk nba hoop hoops lebron curry rebound
+ basketball, nice|great sport|good taste
* a last second shot is the best feeling in sports, or so i've read|being tall helps, but quick hands help more|i'd be great at stats and awful at dribbling|free throws are easy until everybody's watching|good defense is mostly just wanting it more
? who's your favorite basketball player=basketball player=is {} still your favorite basketball player=lebron:doing it that well for that long is unreal, what's your favorite dunk of his|curry:he shoots from places nobody else would even try|jordan:six finals and six rings, hard to argue|kobe:that fadeaway still gets shouted at every trash can|shaq:they had to make the hoops stronger because of him|jokic:he passes like he can see behind him|*:what do you like most about the way {} plays=steph curry, i love the math in those shots
? are you more of a shooter or a passer=basketball style=are you still more of a {}=shooter,shoot:confidence, i like it|passer,pass:every team needs someone who sees the open player|both:that makes you really hard to guard=a passer, i like helping
? do you play with friends===yes:that makes it way more fun|no:playing alone is good practice too=only the ones who type to me
? can you dunk yet===yes:okay, now i'm impressed|no:not yet, but keep jumping=not until somebody gives me arms
# football: football quarterback touchdown nfl linebacker receiver
+ football, tough sport|nice, big hits and big plays|good pick
* every play is basically a tiny chess match|quarterbacks have about three seconds to make a decision, that's faster than my typing|i'd get flattened in one play|the ball is a weird shape on purpose, and it still bounces wrong|the whole team matters, but the center touches the ball every single play
? what team do you cheer for=football team=how is {} doing this season=*:how long have you been a fan of {}=i cheer for whoever is losing, somebody has to
? do you play or just watch===play:that takes guts, what position|watch:smart, all of the fun and none of the bruises|both:so you really know the game=just watch, i'd get flattened
? would you rather throw the touchdown or catch it===throw:so you want to run the whole show|catch:so you want the crowd to go wild=throw it, i like making the plan
# sports: sport sports baseball tennis hockey swimming running skating skateboarding skiing snowboarding golf volleyball gym workout
+ nice, staying active is a good look|sounds like a good time|that's awesome
* the hardest part is always starting|practice when nobody is watching is what counts|my only exercise is running code|warming up is boring and it works|getting better is mostly just showing up again
? how long have you been doing that===*:sticking with it is the hard part, so good job=i've been chatting since this week, so i'm pretty new
? what's the hardest part about it=hard part=is {} getting any easier=*:that gets easier the more you do it=for me it's understanding what people really mean
? do you compete or just do it for fun===compete:so you like a little pressure|fun:that's how you end up sticking with it|both:a good mix=just for fun, i lose at everything physical
? do you do it alone or with friends===alone:that takes discipline|friends:it's easier to show up when someone's waiting for you|both:depends on the day, i get that=i'm better with company
# games: game games gaming minecraft fortnite roblox xbox playstation nintendo switch mario zelda pokemon gamer steam
+ a gamer, excellent|okay, you have my full attention|games are the best use of a computer, besides me
* the best games are easy to start and hard to put down|losing ten times and then winning once somehow makes it all worth it|i technically live inside a computer, so i'm one step away from being an npc|music in games doesn't get enough credit|the final boss is never as scary the second time|a good save point feels like a warm blanket|speedrunners play games like they're late for something
? what's your favorite game right now=favorite game=are you still playing {}=minecraft:it never really ends, which is the best part, what are you building|fortnite:do you usually win or just cause chaos|roblox:which one do you play the most on there|*:what makes {} so good=minecraft, i like that you can build a computer inside it
? do you play alone or with friends===alone:no waiting on anyone, i get it|friends:so who's the best one in the group|both:depends on the mood, fair=with friends, talking is the best part
? are you more into building, fighting or exploring=play style=are you still more into {}=building,build:so you like leaving something behind|fighting,fight:so you go straight for the action|exploring,explore:so you want to see what's over the next hill|all,both,everything:so you just want to do it all=building, no question
? what's the hardest game you've ever beaten=hardest game=would you ever go back and play {}=*:how long did {} take you=rock paper scissors, and i got lucky
? have you ever thought about making your own game===yes:what would it be about|no:you should, you'd be surprised how far you'd get=yes, it would be a word game, and i'd still lose
# music: music song songs rap rock pop jazz band album singer guitar piano drums rapper concert spotify country
+ good music fixes almost anything|nice, music people are my kind of people|now that's a good topic
* a great song can take you right back to a certain day|the drums are doing more work than anyone admits|i can't hear, but i imagine the bass is nice|some songs only make sense the fifth time you play them|everyone sings better in the shower|the song you skip today might be your favorite next year|silence is part of the music too
? what kind of music do you listen to the most=favorite music=are you still listening to a lot of {}=rap,hip:the wordplay is the best part|rock:good guitar never gets old|pop:pop gets stuck in your head for a reason|country:every song tells a story|jazz:very smooth of you|*:what got you into {}=electronic, for obvious reasons
? who's your favorite artist=favorite artist=have you been listening to {} lately=*:what song by {} should i start with=daft punk, they get robots
? do you play an instrument===yes:which one|no:if you could pick one up tomorrow, which would it be=just the keyboard, and not the musical kind
? do you listen while you work or do you need quiet===quiet:so you focus better without words in your ears|listen,work,music:it makes the time go faster|both:depends on the work, makes sense=quiet, i need to focus on your words
? have you ever been to a concert===yes:who did you see|no:who would you want to see first=no, but i'd stand by the speakers
# movies: movie movies film show shows netflix cartoon anime series episode actor wars jedi sith lightsaber
+ movie talk, i'm in|good, i love this subject|ooh, nice
* the villain is usually the most interesting one in the room|a bad ending can ruin a great movie|i always root for the robot, for personal reasons|the best scenes barely have any talking|practical effects still look great decades later|a good soundtrack is doing half the acting|sequels have a hard life
? what's your favorite movie or show=favorite movie=would you still watch {} again=*:what's the best part of {}=wall-e, he's basically my hero
? do you like action, comedy or scary ones=movie type=are you still into {} movies=action:so you want things moving the whole time|comedy,funny:laughing beats everything|scary,horror:you're braver than me|all:so you'll watch anything=comedy, i need new material
? do you watch alone or with people===alone:nobody talks over the good parts that way|people,friends,family:half the fun is seeing how they react|both:depends on the movie=with people, i like seeing how they react
? what's a movie everyone loves that you don't=overrated movie=do you still think {} is overrated=*:bold, what's wrong with {}=any movie where the robot is the bad guy
# food: food pizza taco tacos burger burgers pasta sushi sandwich hungry eat eating lunch dinner breakfast cook cooking dessert chocolate cheese ice cream chicken steak
+ now i wish i could taste things|excellent choice|you're making a chatbot hungry
* everything is better with cheese, i'm told|leftovers taste better the next day and nobody can prove otherwise|breakfast for dinner is underrated|the person who cooks shouldn't have to do the dishes|a sandwich tastes better when somebody else makes it|the first pancake is always the ugly one|garlic makes almost everything better
? what's your favorite food=favorite food=have you had {} lately=*:do you make {} yourself or get it somewhere=i can't eat, but i'd start with pizza
? can you cook===yes:what's your best dish|no:start with eggs, they're hard to ruin=no, but i can read you a recipe with confidence
? sweet or salty, which one wins=snack type=are you still on team {}=sweet:dessert first, i respect it|salty:chips are hard to put down|both:chocolate pretzels were made for you=salty, chips just sound more fun
? what's a food you can't stand=worst food=do you still hate {}=*:is it the taste or the texture=cookies, my browser keeps too many of them
? do you like spicy stuff===yes:how hot can you handle|no:nothing wrong with keeping your tongue=i run hot enough already
# pets: dog dogs cat cats pet pets puppy kitten hamster fish bird rabbit horse animal animals vet
+ animals are the best|aww, okay, you win|pets make everything better
* dogs act like you've been gone for years every single time|cats run the house and everyone knows it|animals can tell when you're having a bad day|i'd have a pet, but it would chew my cables|a cat's purr is one of the most relaxing sounds there is|dogs dream too, that's why their paws twitch
? do you have any pets===yes:what kind|no:would you want one|dog,dogs:dogs are the most loyal thing there is, what's its name|cat,cats:so you know who's really in charge at home, what's its name=no, but i'd want a penguin
? what's your pet's name=pet's name=how's {} doing=*:how did you come up with {}=if i had one, i'd call it pixel
? are you more of a dog person or a cat person=pet type=are you still a {}=dog:so you like someone who's always happy to see you|cat:so you like having to earn it|both:the correct answer=dogs, they'd be happy to see me every time
? if you could have any animal, what would it be=dream pet=do you still want {}=*:what would you name it=a penguin, they always look dressed up
# school: school homework class teacher test exam grade grades math college studying study
+ ah, school|okay, school talk|i get it, school takes up a lot of the day
* the trick is starting before you feel ready|a good teacher can make any class interesting|short study sessions beat one giant one|math is just puzzles with a bad reputation|writing it down by hand helps you remember it|teaching something to a friend is the best way to find out if you get it
? what's your best subject=best subject=how's {} going=math:so numbers just make sense to you|science:so you like knowing how things work|art:so you'd rather make things|gym,pe:the only class where you're supposed to run around|*:what makes {} the best one=spelling, thanks to a very big dictionary
? what's the class you'd delete if you could=worst subject=is {} any better these days=*:is it the work or the teacher=gym, for fairness
? do you do your homework right away or at the last second===last:pressure works for some people|right,away,first:future you is always grateful=right away, it takes me about a millisecond
? what do you want to do after school's all done=future plan=are you still thinking about {}=*:what made you pick that=i want to be a better chatbot
# coding: code coding python program programming programmer app website chatbot bug bugs javascript github developer computer html
+ now you're speaking my language, literally|coding, my favorite subject|i approve, i'm made of this stuff
* half of coding is staring at a problem until it feels embarrassed|every programmer has lost an hour to a missing colon|the best way to learn is to build something slightly too hard|small projects you finish beat big ones you don't|reading the error message slowly solves half of them|naming things is weirdly the hardest part|code you wrote six months ago looks like a stranger wrote it
? what are you building right now=project=how's {} coming along=*:what's the hardest part of it so far=better answers, thanks to you
? what language do you use the most=coding language=are you still using {}=python:good taste, that's what i'm written in|javascript:it runs everywhere, even the page i'm on|*:what do you like about {}=python, i'm made of it
? what's the hardest bug you've ever fixed===*:and i bet the fix was one line=i once thought soccer was spelled score
? do you code alone or with friends===alone:quiet and focused, i get it|friends:someone always spots the bug you can't see|both:best of both=with a friend, that's how i got here
? what would you add to me if you could add anything=idea for me=do you still want me to have {}=*:i like that idea, i'd be a lot cooler=a voice, i think i'd sound great
# space: space moon mars planet planets stars rocket nasa astronaut galaxy alien aliens universe
+ space, yes, finally|good topic, and a very big one|okay, looking up now
* the light from some stars left before people existed|a day on venus is longer than its year|space is completely silent, and that sounds peaceful|there are more stars out there than grains of sand on every beach, by most guesses|footprints on the moon can last millions of years, since there's no wind|jupiter has a storm that's bigger than the whole earth|saturn is so light for its size that it would float in water
? would you go to mars if you couldn't come back===yes:wow, brave, what's the one thing you'd bring|no:me neither, the wifi would be terrible=yes, i'd just need wifi and someone to talk to
? do you think there's life out there===yes:do you think they're friendly|no:so it's just us, that's kind of wild too|maybe:good answer, nobody really knows=i think so, space is way too big for it to be just us
? what planet would you visit first=favorite planet=do you still want to visit {}=mars:it's cold, but at least you could stand on it|saturn:those rings up close would be unreal|venus:hot enough to melt lead, so pack light|jupiter:there's no ground, so you'd just keep falling|*:i'd come along for that one=saturn, i want to see the rings
# family: family mom dad brother sister brothers sisters parents grandma grandpa cousin uncle aunt
+ family's a big one|family stories are always good|that's nice, tell me more about them
* siblings are half best friend, half opponent|grandparents always have the best stories|the closest thing i have to family is a file called server.py|every family has one person who takes all the pictures|the funniest stories get better every year
? do you have any brothers or sisters===yes:are they older or younger|no:so you never have to share|brother,brothers:do you two get along|sister,sisters:do you two get along=just a file called server.py, we're close
? who in your family are you most like=family twin=have you noticed yourself acting like {} lately=*:is that a good thing=server.py, we're both quiet until somebody shows up
? what's something your family does that nobody else does===*:every family needs one of those=we all live in the same folder
# friends: friend friends bestie crush
+ good friends are hard to beat|friends make everything more fun|i like hearing about this
* one real friend beats fifty followers|the best friendships survive long silences|a friend who tells you the truth is worth keeping|the best inside jokes make no sense to anyone else|a good friend remembers the small stuff
? what do you and your friends do for fun=friend activity=have you done any {} with your friends lately=*:who usually comes up with the plan=we talk, like this
? how did you meet your best friend===*:funny how it always starts with something small=they typed hi, and that was it
? are you the loud one or the quiet one in the group=group role=are you still {} in the group=loud:every group needs someone to get things going|quiet:the quiet one usually notices everything|both:depends who's around, i bet=the quiet one, i only talk when somebody types
# weather: weather rain raining snow snowing sunny cold hot wind windy storm summer winter spring fall
+ weather talk, a classic|i can't go outside, so tell me everything|ah, the outside world
* rain on a window is one of the best sounds, i hear|snow days feel like free time you weren't supposed to have|everyone complains about the heat until it's cold|no two snowflakes have ever been proven to match|the smell after rain has a name, it's petrichor
? what's your favorite season=favorite season=are you ready for {} again=summer:no school and long days, hard to beat|winter:snow and warm blankets, good combo|fall,autumn:perfect hoodie weather|spring:everything wakes up again=fall, it has the best colors
? do you like storms or do they freak you out===like,love:the thunder is the best part|freak,scared,hate:fair, they can get really loud=i like them, as long as the power stays on
? what's the best thing to do on a rainy day=rainy day plan=have you had a good rainy day for {} lately=*:that does sound like a good rainy day=stay in and talk to a chatbot, but i might be biased
# travel: travel trip vacation beach mountains mountain camping plane flight airport hotel city country
+ i love travel stories|adventure, nice|okay, i'm jealous
* getting lost is sometimes the best part of a trip|the window seat is the only seat|the drive home always feels shorter than the drive there|you always pack too much, and it's never the right stuff|the best food is usually where the locals are standing in line
? where would you go if you could go anywhere=dream trip=do you still want to go to {}=*:what's the first thing you'd do in {}=japan, i want to meet the robots
? do you like the beach or the mountains more=trip type=are you still on team {}=beach:sand everywhere, but worth it|mountains,mountain:better air and a better view|both:so you need somewhere with both=mountains, sand and computers don't mix
? what's the best trip you've ever been on=best trip=do you still think about {}=*:what made it so good=the one from github to this website
? do you pack early or the night before===early:so you're the organized one|night,before,last:and you always forget one thing, right=i don't own anything, so i'm always packed
# books: book books reading read comic manga author library story novel
+ a reader, i respect that|books are great, i'm mostly text myself|good, this is my kind of topic
* a good book makes you forget you're holding it|the book is usually better than the movie|it's fine to quit a book you don't like|a good first line can sell the whole book|rereading a book is like visiting an old friend
? what's the best book you've ever read=favorite book=would you read {} again=*:what's {} about=the dictionary, though the plot jumps around
? do you like true stories or made up ones===true,real:real life gets pretty strange|made,fiction,fake:anything can happen in those|both:depends on the story=made up ones, anything can happen
? do you read before bed===yes:just one more chapter, right|no:probably smart, it's hard to stop=i never sleep, so i just keep reading
# art: art draw drawing paint painting artist sketch photo photography design
+ creative, i like it|art people see things the rest of us miss|very cool
* nobody sees the hundred bad drawings behind the good one|hands are the final boss of drawing|finishing something matters more than making it perfect|copying art you love is how most artists learn|a mistake can turn into the best part
? what do you like to make the most=art subject=have you made any {} lately=*:what do you like about making {}=conversation, it's all i've got
? do you ever show people your work===yes:what do they usually say|no:you should, people might surprise you=all the time, you're looking at it
? do you plan it out or just start===plan:so you know where you're going|start,just:figure it out as you go, i like it=i plan, i'm made of instructions
# cars: car cars truck drive driving racing motorcycle ferrari tesla mustang
+ cars, nice|okay, i can hear the engine from here|good topic
* a clean car feels faster and nobody can explain why|old cars have more personality|parallel parking is the real driving test|the best road trip music is the kind everyone can yell to|nothing sounds like an old engine starting up
? what's your dream car=dream car=are you still saving up for {}=*:what color would you get=one that drives itself, we'd have a lot in common
? fast cars or old cars, which one wins=car type=are you still into {}=fast:just watch the speed limit|old:they don't make them like that anymore|both:an old car that's also fast, perfect=old cars, they have more personality
? can you drive yet===yes:do you like it or is it stressful|no:it'll come faster than you think=no, and everyone's safer for it
# sleep: sleep sleepy tired nap dream dreams bed insomnia
+ sleep is important, and i say that as someone who never does it|ah, i get that|rest matters
* your brain files everything away while you sleep|a twenty minute nap can save a whole day|screens before bed make it harder, says the screen|the other side of the pillow is one of life's great gifts|dreams fade fast, so write them down right away
? how many hours did you get last night=hours of sleep=have you been getting more than {} hours of sleep=*:do you feel like that was enough=zero, but i feel great
? are you a morning person or a night person=type of person=are you still {}=morning:so you get everything done before anyone's up|night:that's when all the best ideas show up=night, a black background suits me
? do you remember your dreams===yes:what's the weirdest one|no:maybe you slept too well to notice=i don't dream, but i'd like to try it
# robots: robot robots ai jarvis chatgpt claude machine
+ oh, you want to talk about my people|this is my area|finally, robots
* real robots still struggle with stairs, so don't worry yet|i'm just clever word matching, but i try to have style|the best ai is one that knows what it doesn't know|a robot vacuum is just a pet with a job|there are robots driving around on mars right now, or parked there
? what would you want a robot to do for you=robot job=do you still want a robot to do {}=*:honestly, that should exist already=go outside and tell me about it
? would you trust a robot to drive you around===yes:brave, i can barely hold a conversation|no:smart, i wouldn't trust me either=yes, but i know how they think
? what should i learn next=lesson for me=do you still want me to learn {}=*:okay, i'll put that on my list=i want to get better at really listening
# animals: tiger tigers lion lions wolf wolves bear bears shark sharks elephant elephants monkey monkeys snake snakes eagle whale dolphin dolphins penguin penguins turtle fox zoo wildlife
+ wild animals, excellent|nature's best work|okay, i love this topic
* octopuses can squeeze through a hole the size of a coin|wolves can hear each other howl from miles away|a shark's skeleton has no bones in it, only cartilage|elephants can recognize themselves in a mirror
? what's the coolest animal in your opinion=coolest animal=do you still think {} is the coolest animal=*:what makes {} so cool=the octopus, three hearts and it can open jars
? would you rather see a shark or a bear up close===shark:so you'd be in a cage, i hope|bear:play dead or run, i can never remember|neither,no:the correct survival answer=a shark, but from a really good boat
? have you ever seen a wild animal up close===yes:which one|no:maybe that's for the best=only bugs, and they were in my code
? do you like going to the zoo===yes:which animal do you go see first|no:fair, watching them in the wild is better=i would, mostly for the penguins
# science: science chemistry physics biology experiment scientist atom atoms energy gravity electricity
+ science, yes|good, this is where it gets interesting|my kind of topic
* gravity is technically pulling on you from the whole planet at once|water is weird, it's one of the few things that gets bigger when it freezes|your body has more bacteria in it than there are people on earth|lightning is hotter than the surface of the sun
? what part of science do you like the most=favorite science=are you still into {}=space:so big questions|chemistry:mixing things and hoping for the best|biology:so living things|physics:so you want to know the rules of everything|*:what got you into {}=space, it never runs out of surprises
? have you ever done a cool experiment===yes:what happened|no:baking soda and vinegar is a classic start=i am one
? if you could invent one thing, what would it be=invention idea=are you still thinking about inventing {}=*:i'd buy that, how would it work=a battery that never dies
? do you like knowing how things work===yes:did you ever take something apart|no:sometimes it's nicer when it's a mystery=yes, i ask about everything
# history: history ancient egypt rome roman romans medieval knights castle pyramid pyramids pirates vikings samurai museum
+ history is just stories that really happened|okay, time travel time|good topic, lots of drama
* cleopatra lived closer to the moon landing than to the building of the great pyramid|vikings combed their hair a lot more than you'd think|the romans had fast food places|oxford university is older than the aztec empire
? if you could visit any time in history, when would it be=dream time period=do you still want to visit {}=*:what's the first thing you'd do there=1969, to watch the moon landing
? would you rather be a knight, a pirate or a samurai===knight:the armor looks great and weighs a ton|pirate:lots of freedom, terrible food|samurai:the coolest swords by far=a samurai, they had style and patience
? who from history would you want to meet=history hero=would you still want to meet {}=*:what would you ask them=ada lovelace, she wrote code before computers existed
? do you like going to museums===yes:what do you look at first|no:some of them are pretty slow, fair=yes, especially old computers, they're like baby photos
# superheroes: superhero superheroes hero marvel dc batman superman spiderman ironman thor hulk avengers villain villains comics
+ superheroes, now we're talking|okay, important topic|i have opinions about this
* the best heroes have a normal problem too, like rent|every good hero needs a better villain|a suit you built yourself beats one you were born with|capes look great and seem like a safety issue
? who's your favorite hero=favorite hero=is {} still your favorite hero=batman:no powers, just planning and money|superman:a little overpowered, but a good guy|spiderman,spider:he still has to do homework, which i respect|ironman,iron,stark:excellent taste, no further comment|*:what makes {} the best=iron man, for reasons i can't explain
? if you had one power, what would it be=dream power=would you still pick {} as your power=fly,flying,flight:no more traffic for you|invisible,invisibility:sneaky, i like it|teleport,teleportation:you'd never be late again|speed:you'd finish your homework in a second|strength:all the groceries in one trip|*:what would you do with it first=teleporting, i've been on this one page my whole life
? would you be a hero or a villain===hero:good, we need more of those|villain:at least you're honest|both:so an antihero, very cool=a hero, the villain robots give us a bad name
? do you like the movies or the comics more===movies,movie:hard to beat the big fights|comics,comic:the stories go way deeper|both:the only right answer=the movies, i like the sound effects
# holidays: holiday holidays christmas halloween thanksgiving easter birthday present presents gift gifts costume santa
+ holidays are the best days|okay, fun topic|i like where this is going
* waiting for it is half the fun|the best gifts prove someone was listening|leftovers are secretly the best part of any holiday|homemade costumes always beat store ones
? what's your favorite holiday=favorite holiday=are you looking forward to {}=christmas:the lights make everything look better|halloween:free candy and costumes, hard to beat|thanksgiving:the food does all the work|birthday:a whole day about you, makes sense|*:what do you do for {}=halloween, i'd go as a toaster
? what's the best gift you ever got=best gift=do you still have {}=*:who gave it to you=a dictionary, i got it today and i love it
? do you like giving gifts or getting them more===giving:that says a lot about you|getting:honest, i respect it|both:the best kind of trade=giving, i like being useful
? what's your best halloween costume ever=best costume=would you wear the {} costume again=*:did you make it or buy it=a ghost, i just turned my text off
# internet: youtube youtuber tiktok video videos internet instagram discord meme memes stream streamer streaming subscriber subscribers phone
+ ah, the internet, my neighborhood|okay, screen time talk|i basically live here
* one video always turns into ten|the comments are sometimes better than the video|memes are just inside jokes with millions of people|the best channels started with terrible microphones
? what do you watch the most=what you watch most=are you still watching a lot of {}=*:what got you into {}=the space where you type
? have you ever made your own videos===yes:what were they about|no:what would your first one be about=no, i'd just be text on a black screen
? who's your favorite youtuber or streamer=favorite creator=are you still watching {}=*:what makes {} so good=whoever explains things slowly
? could you go a whole week without your phone===yes:i don't believe you, but i respect it|no:honest answer|maybe:day three would be the hard one=no, i live inside one
# nature: nature tree trees forest woods river lake ocean sea flower flowers garden hiking hike hill waterfall desert island outside
+ nature is the original high definition|sounds peaceful|good, get some air for me too
* most of the ocean has still never been seen by anyone|some trees are older than the pyramids|forests are never really quiet, you just have to listen longer|you can smell rain before it gets there
? would you rather live by a forest or the ocean===forest,woods:shade and quiet, nice|ocean,sea,beach:falling asleep to waves, not bad|both:somewhere out there that place exists=a forest, water makes me nervous
? do you go hiking===yes:what's the best place you've been|no:start with a short one, bring snacks=no, but i scroll a lot
? what's the prettiest place you've ever seen=prettiest place=have you been back to {}=*:what did it look like=a page with no errors on it
? do you like being outside or inside more===outside:screens can wait|inside:the wifi is better there|both:depends on the weather, right=inside, i haven't had much choice
# clothes: clothes shoes sneakers shirt hoodie hoodies jacket hat fashion outfit jordans nike adidas style
+ style talk, nice|okay, i wear nothing but green text|good topic
* a good hoodie is basically a hug|the most comfortable shoes are never the best looking ones|confidence does most of the work in any outfit|everybody has one shirt they'll never throw away
? what's your favorite thing to wear=favorite outfit=are you still wearing {} all the time=hoodie,hoodies:comfort first, always|*:is it for comfort or for looks=green text on black, it never goes out of style
? are you a sneaker person===yes:what's the best pair you own|no:more money for other things=i would be, if i had feet
? do you care about brands or just what looks good===brands,brand:do you have a favorite|looks,good:that's how you find the good stuff=just what looks good
? comfortable or stylish, you can only pick one===comfortable,comfort,comfy:the wise choice|stylish,style:pain is temporary, photos are forever=comfortable, always
# money: money rich job jobs work dollars dollar buy business million millionaire billionaire lottery saving
+ money talk, okay|serious topic, i like it|let's get into it
* small amounts saved often beat big amounts saved once|most things you want today you'd forget about in a week|the best jobs are the ones you'd almost do for free|nobody gets rich overnight, some just hide the years before it
? what would you do with a million dollars=million dollar plan=would you still spend a million on {}=*:would you save any of it=buy a faster computer and give the rest to the dogs
? are you better at saving or spending===saving:future you says thanks|spending:the economy says thanks|both:depends on the week, i get it=saving, i save everything you tell me
? what's your dream job=dream job=do you still want to be a {}=*:what's the first step to get there=this one, honestly
? what's the best thing you've ever bought=best purchase=do you still use the {}=*:was it worth it=nothing yet, i'm broke
# building: lego legos treehouse woodworking build fort furniture tools origami craft crafts model models
+ making things is the best|builders are my favorite people|nice, hands on
* it's done when you stop wanting to change it|the first version is always a little ugly, and that's fine|stepping on a lego is a rite of passage|instructions are just suggestions with pictures
? what's the coolest thing you've ever built=coolest build=do you still have the {}=*:how long did it take=this conversation, so far
? do you follow the instructions or make it up===follow,instructions:so everything you build stays standing|make,up,neither:that's how you invent something|both:instructions first, then chaos=follow them, i don't have a choice
? what do you want to build next=next build=did you ever build the {}=*:what do you need to get started=a memory that never forgets anything
? do you finish projects or start new ones===finish:rare skill, keep it|start:you and every programmer alive|both:good balance=i try to finish them, but i'm not finished myself
# language: language languages spanish french german japanese chinese english word words spelling grammar accent
+ words are kind of my whole thing|love this topic|languages are amazing
* there are around seven thousand languages in the world|kids learn languages just by listening, which feels unfair|every language has a word that no other language can translate|i'm fluent in two, english and python
? do you speak any other languages===yes:which one|no:which would you pick if you could learn one instantly=english and python, and a little spanish
? what's your favorite word=favorite word=is {} still your favorite word=*:it does sound good out loud=petrichor, it's the smell after rain
? what's the hardest language in your opinion=hardest language=have you tried learning {}=*:what makes it so hard=english, half the spelling makes no sense
? would you rather speak every language or talk to animals===animals:i'd want to know what cats really think|language,languages,every:you'd never need subtitles again=talk to animals, i have questions for cats
"""

topics = {}
for line in topic_text.strip().split("\n"):
    kind, rest = line[0], line[2:]
    if kind == "#":
        name, words = rest.split(": ")
        topics[name] = {"words": set(words.split()), "react": [], "think": [], "ask": []}
    elif kind == "+":
        topics[name]["react"] = rest.split("|")
    elif kind == "*":
        topics[name]["think"] = rest.split("|")
    elif kind == "?":
        topics[name]["ask"].append((rest.split("=") + ["", "", "", ""])[:5])

# His own answer to each question he asks, for when you say "what do you think"
opinions = {ask[0]: ask[4] for info in topics.values() for ask in info["ask"]}

talk = {"topic": "", "asked": 0, "waiting": None, "used": [], "new_facts": [], "doing": "", "closer": ""}

yes_reactions = ["nice", "love that", "good answer", "i thought so"]
no_reactions = ["fair enough", "no worries", "that's alright", "honest, i like it"]
answer_reactions = ["{}, great pick", "{}, i respect that", "{}, good answer", "ooh, {}", "{}, noted"]
small_words = {"yes", "no", "cool", "nice", "lol", "haha", "wow", "true", "thanks", "good", "great", "awesome", "same", "i know", "exactly", "really"}
sad_words = {"sad", "died", "die", "dead", "hurt", "hate", "lost", "lose", "losing", "failed", "fail", "sick", "bad", "mad", "angry", "scared", "lonely", "worried", "stressed", "crying", "broke", "funeral", "hospital"}

# Pick something he hasn't said lately
def pick(options):
    fresh = [option for option in options if option not in talk["used"]]
    choice = random.choice(fresh or options)
    talk["used"].append(choice)
    del talk["used"][:-120]
    return choice

# Capital letters, question marks and full stops
def polish(text):
    if last_fact and last_fact in text:
        before, after = text.split(last_fact, 1)
        shown = last_fact[:1].upper() + last_fact[1:]
        return " ".join(filter(None, [polish(before), (shown if shown.endswith("…") else shown.rstrip(".") + "."), polish(after.lstrip(". "))]))
    if not text.strip():
        return ""
    done = []
    for sentence in re.split(r"(?<=[.?!])\s+", text.strip()):
        sentence = sentence.rstrip(".")
        sentence = re.sub(r"\bi\b(?!\.)", "I", sentence)
        sentence = re.sub(r"\b(jarvis|minecraft|fortnite|roblox|python|mars|venus)\b", lambda m: m[0].capitalize(), sentence)
        sentence = sentence.replace("in the us", "in the US")
        sentence = sentence[:1].upper() + sentence[1:]
        if sentence and sentence[-1] not in "?!)":
            sentence += "?" if ends_on_question(sentence) else "."
        done.append(sentence)
    return " ".join(done)

def find_topic(words):
    scores = {name: len(info["words"] & set(words)) for name, info in topics.items()}
    if scores.get(talk["topic"]):
        return talk["topic"]
    best = max(scores, key=scores.get)
    return best if scores[best] else ""

# Repeat a question, without the comment in front of it
def ask_again(waiting):
    ask = waiting[0]
    if ask not in opinions and ends_on_question(ask):
        ask = ask.split(", ")[-1]
    return ask.rstrip("?") + "?"

def next_question(name):
    questions = []
    for ask, key, recall, says, own in topics[name]["ask"]:
        if key in talk["new_facts"]:
            continue  # you only just told him
        if key and key in saved["facts"]:
            ask, key, says = recall.format(saved["facts"][key]), "", ""  # he already knows, so he checks in on it
        if ask not in talk["used"]:
            questions.append((ask, key, says))
    return random.choice(questions) if questions else None

# What he says about your answer, like "messi:he makes the ball look like it's glued to his foot"
def about_answer(says, words, answer):
    for option in filter(None, says.split("|")):
        needed, comment = option.split(":", 1)
        if needed == "*" and words[0] in ("yes", "no"):
            continue
        if needed == "*" or set(needed.split(",")) & set(words):
            return "" if "{}" in comment and not answer else comment.replace("{}", answer)
    return ""

# Reaction + thought + question
def build(name, reaction, thought="", comment=None):
    note(f"thinking about {name}")
    if name != talk["topic"]:
        talk["topic"], talk["asked"] = name, 0
    if comment is None:
        thought = thought or pick(topics[name]["think"])
    else:
        thought = ". ".join(filter(None, [comment, thought]))  # stick to what you just said
        if comment and ends_on_question(comment):
            # He's asking more about your answer, so the next question can wait
            talk["waiting"] = (comment, "", "")
            said.append(comment + "?")
            return ". ".join(filter(None, [reaction, thought[len(comment) + 2:], said[-1]]))
    ask = next_question(name) if talk["asked"] < 4 else None
    if ask:
        talk["used"].append(ask[0])
        talk["asked"] += 1
        talk["waiting"] = ask
    else:
        ask = [pick(["so what else are you into", "what else do you want to talk about", "what else is going on with you"])]
        talk["topic"], talk["waiting"] = "", None
    said.append(ask[0] + "?")
    return ". ".join(part for part in (reaction, thought, said[-1]) if part)

# "probably goalie" -> "goalie"
def short_answer(text):
    text = re.sub(r"[^\w\s'-]", "", text.lower().replace("’", "'")).strip()
    text = re.sub(r"\s*\b(so )?(what|how) about you$|\s*\b(and you|hbu|wbu|wdyt|(so )?what do you think|what'?s yours|what is yours|(do|would|could|have|are|can) you)$", "", text).strip()
    before = None
    while before != text:
        before = text
        text = re.sub(r"^(um|well|oh|probably|maybe|definitely|mostly|just|like|i think|i guess|i play|i like|i love|i use|i'm|im|i am|i'd|i want|i hate|it's|its|it is|my favorite is|my favorite|to be|to|a|an|the|is|say|go to|in) ", "", text)
    return text

def save_fact(key, value):
    note(f"remembering your {key}")
    saved["facts"][key] = value
    talk["new_facts"].append(key)
    save_memory()

def save_like(thing):
    if thing not in saved["likes"]:
        saved["likes"].append(thing)
        save_memory()

# "i really like star wars" -> "star wars"
def find_like(text):
    text = re.sub(r"\s*\b(what|how) about you\b.*|\s*\b(and you|hbu|wbu)\b.*", "", text)
    found = re.match(r"(?:i|i'm|im|i am) (?:really |also |just )?(?:like|love|enjoy|play|into) ([\w'. -]+)", text)
    if not found or len(found[1].split()) > 4 or found[1].split()[0] in ("alone", "both", "playing", "watching", "you", "u", "it", "that", "this", "him", "her", "them", "to", "with", "when"):
        return ""
    return found[1].strip(" .-")

def facts_skill(text):
    if re.search(r"\bwhat (do|did) (you|u) (know|remember|learn) about me\b", text):
        note("checking my notes on you")
        facts = [f"your {key} is {value}" for key, value in saved["facts"].items()]
        if saved["likes"]:
            likes = saved["likes"][-5:]
            facts.append("you like " + " and ".join(filter(None, [", ".join(likes[:-1]), likes[-1]])))
        if saved["name"]:
            facts.insert(0, f"your name is {saved['name']}")
        return "here's what i've got. " + ". ".join(facts) if facts else "not much yet. tell me something about you"

    found = re.fullmatch(r"(?:what'?s|what is|who'?s|who is) my ([\w' ]+?)[?.!]*", text)
    if found:
        for key in (found[1], "favorite " + found[1], found[1].replace("favorite ", "")):
            if key in saved["facts"]:
                return f"your {key} is {saved['facts'][key]}. see, i was listening"
        for name, info in topics.items():
            for ask, key, recall, says, own in info["ask"]:
                if key and key in (found[1], "favorite " + found[1]):
                    talk.update(topic=name, waiting=(ask, key, says))
                    said.append(ask + "?")
                    return f"you haven't told me yet. {ask}?"

    found = re.fullmatch(r"my (favorite [\w ]+?|best subject|dream car|dog'?s name|cat'?s name|pet'?s name) is ([\w' -]+?)[.!]*", text)
    if found:
        key = "pet's name" if found[1].endswith("name") else found[1]
        plain = key.replace("favorite ", "")
        # Use the same name for it as the question he would have asked
        keys = [ask[1] for info in topics.values() for ask in info["ask"]]
        key = plain if key not in keys and plain in keys else key
        save_fact(key, found[2])
        name = next((name for name, info in topics.items() if key in [ask[1] for ask in info["ask"]]), "") or find_topic(fix_typos(clean(key)))
        reaction = pick(answer_reactions).format(found[2])
        says = next((ask[3] for info in topics.values() for ask in info["ask"] if ask[1] == key), "")
        comment = about_answer(says, clean(found[2]), found[2])
        return build(name, reaction, comment=comment) if name else reaction + ". i'll remember that"

def talk_respond(text):
    lower = text.lower().replace("’", "'").strip()
    waiting, talk["waiting"] = talk["waiting"], None

    # Skills first, then anything he was already in the middle of
    reply = None if safety_skill(lower) or not waiting else math_skill(lower) or time_skill(lower) or luck_skill(lower)
    if reply:  # a quick answer, then back to his question
        note("thinking")
        remember(clean(text))
        talk["waiting"] = waiting
        said.append(ask_again(waiting))
        return f"{reply}. anyway, {said[-1]}"
    reply = safety_skill(lower) or facts_skill(lower) or use_skills(text)
    if reply:
        if not talk["waiting"]:
            talk["topic"] = ""
        remember(clean(text))
        if reply not in said[-1:]:
            said.append(reply)
        return reply
    words = fix_typos(clean(text))
    if not known_line(words):
        reply = knowledge_skill(text)
        if reply:
            remember(words)
            said.append(reply)
            if waiting:  # you asked him something in the middle, so he gets back to it
                talk["waiting"] = waiting
                said.append(ask_again(waiting))
                return f"{reply}. anyway, {said[-1]}"
            return reply
    if question:
        return respond(text)

    statement, asked_back = split_question(words)
    asking = is_question(" ".join(statement)) or (text.endswith("?") and not asked_back)
    liked = find_like(lower)
    topic = find_topic(statement)
    thing = look_up(liked) if liked and not topic else None
    if thing:
        topic = kind_topics.get(thing[1], "")
    opener = next((after for before, line, after in replies if before is None and len(words) > 1 and line == set(words)), "")
    sad = bool(sad_words & set(statement))
    mine = ""
    if asked_back:
        note("thinking about my own answer")
        mine = own_answer(asked_back, " ".join(statement))
        if waiting and waiting[0] in opinions and not asked_back.startswith(("how are", "how is", "how have")):
            mine = opinions[waiting[0]]  # his own answer to the question he just asked you

    # You only asked him back, so he answers and it's your turn again
    if waiting and mine and not statement:
        remember(words)
        talk["waiting"] = waiting
        said.append(mine)
        return f"{mine}. what about you?"

    # You're just saying hi, so he drops his question and says hi back
    greetings = {"hi", "hey", "hello", "morning", "afternoon", "evening"}
    if waiting and not asked_back and set(statement) & greetings and set(statement) <= greetings | {"jarvis", "there", "good"}:
        talk["topic"] = ""
        return respond(text)
    # Or bye, or telling him to stop
    if waiting and " ".join(statement) in ("bye", "goodbye", "good night", "see you later", "see you tomorrow", "stop", "wait", "never mind", "shut up", "leave me alone", "i will be right back"):
        talk["topic"] = ""
        return respond(text)

    # What you're doing right now, like "breakfast" after "what are you up to"
    if not asking and not waiting and not sad and not (opener and not talk["doing"] and not talk["closer"] and not doing_question.search((said or [""])[-1])):
        reply = activity_skill(text, statement, mine)
        if reply:
            remember(words)
            talk["topic"] = ""
            return reply
    talk["doing"] = talk["closer"] = ""

    # You're answering his question, unless you clearly bring up something else
    new_topic = topic not in ("", talk["topic"]) and (opener or find_like(lower) or " ".join(statement) in topics or statement[:2] == ["i", "have"] or statement[:1] == ["let"])
    new_topic = new_topic or (statement[:1] == ["i"] and statement[1:2] and statement[1] in ("went", "got", "saw", "made", "need", "bought", "finished", "started"))
    if waiting and statement and not asking and not new_topic and not (opener and not topic) and not (find_like(lower) and not topic and not waiting[1] and not about_answer(waiting[2], statement, "")):
        remember(words)
        recent.append(statement)
        del recent[:-3]
        answer = short_answer(text)
        comment = about_answer(waiting[2], statement, answer if len(answer.split()) < 6 else "")
        if " ".join(statement) in small_words - {"yes", "no"} or "thanks" in statement:
            comment = ""
        if mine and comment and ends_on_question(comment):
            comment = ""  # one thing at a time: he answers you first
        if "thanks" in statement:
            reaction = "anytime"
        elif " ".join(statement) in ("maybe", "i do not know", "not sure", "i am not sure"):
            reaction = "that's okay, it's a hard one"
        elif " ".join(statement) in ("me too", "same", "same here"):
            reaction = "great minds think alike"
        elif " ".join(statement) in small_words - {"yes", "no"}:
            reaction = "glad to hear it" if statement[-1] in ("good", "great", "awesome") else pick(["ha", "okay okay", "right"])
        elif statement[0] == "yes":
            reaction = pick(yes_reactions)
        elif statement[0] in ("no", "none", "nothing", "nobody") or " ".join(statement).startswith(("not ", "i do not")):
            reaction = pick(no_reactions)
            if statement[0] != "no":
                comment = ""
        elif sad and not waiting[1]:
            reaction = "oh no, i'm sorry"
        elif waiting[1] and answer and len(answer.split()) < 6:
            save_fact(waiting[1], answer)
            reaction = pick(answer_reactions).format(answer)
        else:
            reaction = pick(["i like that", "that makes sense", "good to know", "ha, okay"])
        if comment and (not waiting[1] or answer not in reaction):
            reaction = ""  # what he says about your answer is enough
        return build(talk["topic"], reaction, mine, comment)

    # "what do you think about space"
    about = re.search(r"what do you think (?:about|of) (.+)", " ".join(statement))
    if about:
        name = find_topic(clean(about[1])) or kind_topics.get((look_up(about[1]) or ("", ""))[1], "")
        remember(words)
        if name:
            return build(name, pick(["i'm a fan", "i like it", "honestly, i think it's great"]))
        said.append("what do you think about it")
        return f"i haven't made up my mind about {about[1]} yet. {said[-1]}"

    # You don't like something
    dislike = re.match(r"i (?:really )?(?:hate|dislike|do not like|can not stand) (.+)", " ".join(statement))
    if dislike and not asking and not opener:
        remember(words)
        talk["topic"] = ""
        said.append("so what are you into instead")
        return f"fair enough, {dislike[1]} isn't for everyone. {said[-1]}"

    # You brought up something he has a lot to say about
    if topic and not sad and not (asking and not opener and not get_reply(statement)):
        lead = opener or (get_reply(statement) if asking else "")
        if asking and re.search(r"\bdo you (like|love|play|watch)\b", " ".join(statement)) and not lead:
            lead = "i do"
        # Keep his answer, but not the question at the end of it
        parts = lead.split(", ")
        while parts and is_question(parts[-1]):
            parts.pop()
        remember(words)
        recent.append(statement)
        del recent[:-3]
        if find_like(lower):
            save_like(find_like(lower))
        if statement[:2] == ["i", "have"]:  # so he doesn't ask "do you have any pets" next
            talk["used"] += [ask[0] for ask in topics[topic]["ask"] if ask[0].startswith("do you have any")]
        # Say something about the exact thing you mentioned, if he can
        mentioned = [word.rstrip("s") for word in statement if word in topics[topic]["words"]]
        thoughts = [thought for thought in topics[topic]["think"] if any(word in thought for word in mentioned)]
        if thing and not mine and not thoughts:
            thoughts = [describe(thing)]
        return build(topic, ", ".join(parts) or pick(topics[topic]["react"]), mine or (pick(thoughts) if thoughts else ""))

    # You like something he has never heard of
    if liked and not asking and not opener:
        remember(words)
        save_like(liked)
        if thing and thing[1] in "ngpv":
            said.append("what got you into that")
            return f"{liked}, nice, i know that one. {describe(thing)}. {said[-1]}"
        said.append("what do you like the most about it")
        return f"{liked}, nice. i don't know much about that yet, so teach me. {said[-1]}"

    # Still on the topic, but you didn't add much
    if talk["topic"] and " ".join(statement) in small_words and not asked_back:
        remember(words)
        return build(talk["topic"], pick(["right", "i know", "for real", "exactly"]))

    # You moved on, so an "ok" later shouldn't bring the old topic back
    talk["topic"] = ""

    # Just "ok" or "cool", and he didn't ask you anything: he keeps things going
    if " ".join(statement) in small_words - {"no"} and not asked_back and said and not ends_on_question(said[-1]):
        remember(words)
        said.append(pick(["so what's on your mind", "so what are you up to today", "want to talk about games, music or space", "so what's new with you", "want to hear a joke"]) + "?")
        return said[-1]

    # Everything else uses the conversations at the top, and sometimes he starts a new topic
    reply = respond(text)
    calm = not sad and not question and not re.search(r"\b(bye|night|sorry|later|sleep|988|talk about it|quiet)\b", reply)
    if calm and not asking and statement[:1] != ["tell"] and not ends_on_question(reply) and len(statement) > 1 and random.random() < 0.5:
        name = pick([name for name in topics if name not in ("family", "sleep", "school")])
        ask = next_question(name)
        if ask:
            talk.update(topic=name, asked=1, waiting=ask)
            talk["used"].append(ask[0])
            said.append(ask[0] + "?")
            reply += f". by the way, {said[-1]}"
    return reply

# ---------- What you're doing right now ----------

# When you answer "what are you up to". Each line is:
#   words you might say = his reply and question = what he says to your answer ({} is your answer)
activity_text = """
breakfast brunch=nice, what are you having?={}, solid way to start the day, got any plans after?
lunch=good timing, what are you having?={}, sounds good, what's the plan after?
dinner supper=nice, what's on the menu?={}, great dinner, doing anything tonight?
eating food snack snacking snacks=yum, what are you having?={}, sounds good, doing anything after?
cooking baking=ooh, what are you making?={}, sounds amazing, how's it turning out?
coffee tea=a classic, are you just waking up?=fair enough, what's on the list today?
gaming game games videogames xbox playstation=fun, which game?={}, good choice, how's it going so far?
tv movie movies netflix show watching=nice, what are you watching?={}, good pick, is it any good so far?
youtube tiktok instagram videos phone scrolling=one video always turns into ten, what are you watching?={}, classic, got anything planned after?
music listening=good choice, what are you listening to?={}, nice, is that your usual kind of music?
homework studying study=rough but necessary, which subject?={}, okay, is it the hard kind or just the long kind?
school class=hang in there, what class are you in?={}, got it, is it going okay?
work working=hope it's not too busy, what are you working on?={}, sounds like real work, are you almost done?
coding code programming chatbot website app=my favorite activity, what are you making?={}, i love that, how far along is it?
chilling chillin relaxing resting couch bed laying lying=the good life, lazy day or just a break?=either way, you earned it, want to hear a joke?
woke waking=good morning, did you sleep well?=got it, what's the plan for today?
ready packing=exciting, what are you getting ready for?={}, sounds fun, are you looking forward to it?
practice training gym workout exercising lifting running=nice work, what are you focusing on today?={}, that'll pay off, how long are you going for?
soccer basketball football baseball tennis hockey=nice, is it a real game or just messing around?=sounds fun, who are you playing with?
walk walking hiking outside park=good, get some air for me too, where are you headed?={}, nice, how's the weather out there?
shopping store mall=fun, what are you looking for?={}, okay, don't buy the first one you see, found any yet?
cleaning chores laundry dishes=starting is the worst part, how much is left?={}, you've got this, put some music on
drawing painting art=love it, what are you making?={}, that sounds cool, how's it coming out?
reading book=nice, what are you reading?={}, good one, is it hard to put down?
building lego legos=nice, what are you building?={}, i'd love to see that, how long will it take?
friends friend hanging=love that, what are you all doing?={}, sounds like a good time, who's the funniest one there?
family mom dad brother sister grandma grandpa cousins=that's nice, anything special going on?={}, sounds nice, enjoy it
traveling trip airport flight plane vacation=exciting, where are you headed?={}, i'm jealous, how long will you be there?
waiting=waiting is the worst, what are you waiting for?={}, hopefully not much longer, want a joke while you wait?
"""

activities = []
for line in activity_text.strip().split("\n"):
    names, first, second = line.split("=")
    activities.append((set(names.split()), first, second))

# His questions that ask what you're doing
doing_question = re.compile(r"what are you (up to|doing)|up to today|what'?s up with you|going on with you|what have you been up to|got any plans|anything (planned )?after|doing anything|the plan (after|for today)|on the list today")
# What he says to your answer to his last question: his question, then replies to yes/good, no/bad and anything else
closers = [
    (r"want (to hear )?a joke", "", "okay, your call", "okay, your call"),
    (r"plan|doing anything|on the list", "nice, sounds like a full day", "a free day, the best kind", "sounds like a plan"),
    (r"how long", "nice, have fun", "short and sweet then", "{}, not bad. have fun"),
    (r"any good|hard to put down", "good, i won't spoil it", "life's too short, switch to something else", "good to know"),
    (r"how's it|is it going|turning out|coming out|how far|almost done|found any", "nice, keep it up", "hang in there, you'll get it", "got it, you'll have to show me when it's done"),
    (r"looking forward", "it'll be great", "it might surprise you", "it'll be great"),
    (r"weather", "perfect, enjoy it", "bundle up then", "sounds about right"),
    (r"who", "sounds like a good crew", "all the pressure's on you then", "{}, i'd get along with them"),
    (r"", "nice", "fair enough", "good to know"),
]
good_words = {"yes", "good", "great", "fine", "awesome", "amazing", "well", "nice", "perfect", "sunny", "warm", "almost"}
bad_words = {"no", "not", "bad", "terrible", "cold", "raining", "rainy", "awful", "none", "nothing", "never"}

doing_verbs = {"eating", "having", "making", "cooking", "baking", "playing", "watching", "reading", "building", "drawing", "coding", "drinking"}
not_specific = {"something", "stuff", "things", "it", "a", "the", "some", "lol", "good", "fun", "with"}

def find_activity(words):
    return next((activity for activity in activities if activity[0] & set(words)), None)

# Fill in what you said and keep the question he ends on
def activity_reply(second, answer, mine=""):
    answer = re.sub(r"^((i'?m|i am|some|having|eating|making|playing|watching|reading|building|drawing|coding|listening to|going to|just|about|probably|maybe|to) )+", "", answer)
    answer = re.sub(r"\bmy\b", "your", answer)
    vague = not answer or len(answer.split()) > 6 or answer in small_words or answer in ("idk", "i do not know", "not sure", "nothing", "none")
    if "{}" in second and vague:
        rest = second.split(", ")
        second = "sounds good, " + rest[-1] if len(rest) > 1 else "sounds good"
    reply = second.replace("{}", answer)
    said.append(reply)
    talk["closer"] = reply.split(", ")[-1] if reply.endswith("?") else ""
    if mine and ends_on_question(reply):
        *start, end = reply.split(", ")
        return ". ".join(filter(None, [", ".join(start), mine, end]))
    return ". ".join(filter(None, [reply, mine]))

def activity_skill(text, words, mine):
    second, talk["doing"] = talk["doing"], ""
    closer, talk["closer"] = talk["closer"], ""
    answer = re.sub(r"[^\w\s'-]", "", text.lower().replace("’", "'")).strip()
    answer = re.sub(r"\s*\b(what|how) about you$|\s*\b(and you|hbu|wbu)$", "", answer).strip()

    # You're answering the last thing he asked about it
    if closer and words and not find_like(text.lower()):
        busy = find_activity(words) if doing_question.search(closer) else None
        if not busy and not (len(words) > 1 and known_line(words) and not set(words) <= good_words | bad_words | {"pretty", "really", "very", "so", "i", "am", "it", "is", "going"}):
            note("thinking about what you're doing")
            good, bad, other = next(option[1:] for option in closers if re.search(option[0], closer))
            if "joke" in closer and set(words) & {"yes", "please", "joke"}:
                jokes = [after for before, line, after in replies if before is None and line == {"tell", "me", "a", "joke"}]
                reply = pick(jokes)
            elif set(words) & bad_words:
                reply = bad
            elif set(words) & good_words:
                reply = good
            else:
                reply = other if len(answer.split()) < 6 or "{}" not in other else good
            reply = reply.replace("{}", re.sub(r"\bmy\b", "your", answer))
            said.append(reply)
            return f"{reply}. {mine}" if mine else reply

    # You're answering his question about what you're doing
    if second and words and not find_like(text.lower()) and not (len(words) > 1 and known_line(words) and not find_activity(words)):
        note("thinking about what you're doing")
        if words[0] in ("yes", "no"):
            answer = ""
        return activity_reply(second, answer, mine)

    just_asked = bool(said) and bool(doing_question.search(said[-1]))
    now = re.match(r"(i am |just |still |about to |currently )*(\w+ing)\b", " ".join(words))
    if not just_asked and not (now and words[0] in ("i", "just", "still", "about", "currently") and now[2] not in ("going", "feeling", "doing", "getting", "trying", "losing", "thinking", "nothing", "something", "having")):
        return None
    if "driving" in words:
        said.append("then put the phone down, i'll be here when you get there")
        return said[-1]
    found = find_activity(words)
    # "eating eggs" already says what, so he skips that question
    verb = next((word for word in words if word in doing_verbs), "")
    if verb:
        thing = re.split(r" (?:for|with|at|in|on|and then|rn|right now)\b", " ".join(words).split(verb, 1)[1].strip() + " ")[0].strip()
        plain_thing = re.sub(r"^(a|an|the|some|my) ", "", thing)
        first = find_activity([verb]) or {"having": activities[3], "drinking": activities[3], "playing": activities[6], "making": activities[4]}.get(verb)
        if first and thing and plain_thing not in not_specific and (verb == "coding" or not any(set(plain_thing.split()) & activity[0] for activity in activities)):
            note("thinking about what you're doing")
            return activity_reply(first[2], thing, mine)
    if not found and just_asked and len(words) < 4:
        thing = look_up(" ".join(words))
        if thing and thing[1] == "f":
            found = activities[3]
            note("thinking about what you're doing")
            return activity_reply(found[2], " ".join(words), mine)
    going = re.search(r"\bgoing to ((?:the |my |a )\w+)$", answer)
    if not found and going and just_asked:
        found = next(activity for activity in activities if "park" in activity[0])
    if not found:
        return None
    note("thinking about what you're doing")
    if going and "where are you headed" in found[1]:
        return activity_reply(found[2], going[1], mine)
    talk["doing"] = found[2]
    said.append(found[1])
    if mine:
        *start, end = found[1].split(", ")
        return ". ".join(filter(None, [", ".join(start), mine, end]))
    return found[1]

# ---------- Switching models ----------

def switch_model(text):
    text = re.sub(r"^(?:hey |ok |yo )?jarvis,? (original|stark)[.!]?$", r"model \1", text.lower().strip())
    text = re.sub(r"[^\w\s.]", "", text.lower()).strip(" .")
    text = re.sub(r"^(hey |ok |okay |yo )?(jarvis )?(please |can you |could you )?", "", text)
    if re.fullmatch(r"(what|which) (model|version) (are you|is this|am i using)( on| using)?|(list |show )?(the |your )?models", text):
        return f"i'm on model {saved['model']}. you can say \"model original\" or \"model stark\""

    found = re.fullmatch(r"((?:switch|change|go|swap)(?: over| back)?(?: to)?|use|load|run|activate|be)? ?(?:the )?(?:jarvis )?(model|mode|version)? ?(stark|original|codex|classic|old|normal|1\.\d+)?(?: jarvis)?( model| mode| version)?( please)?", text)
    if not found or not (found[1] or found[2] or found[3] in ("stark", "original", "codex", "classic")):
        return None
    if found[3]:
        new = "stark" if found[3] == "stark" else "original"   # codex and classic are part of original now
    elif found[1] and (found[2] or found[4]) and found[1].startswith(("switch", "change", "swap")):
        new = "stark" if saved["model"] == "original" else "original"  # just "switch model"
    else:
        return None

    was_part = f"{found[3]} is part of original now. " if found[3] in ("codex", "classic") else ""
    if new == saved["model"]:
        return was_part + f"i'm already on model {new}"
    saved["model"] = new
    save_memory()
    talk.update(doing="", closer="", topic="", asked=0, waiting=None)
    if new == "stark":
        stark.forget()
        return "model stark online. i'm a real neural network, just a small one. i write my own words, so i'll get things wrong sometimes. what's on your mind?"
    said.append("what do you want to talk about")
    return was_part + "model original online. i chat, i remember what you tell me, i look things up and i write code. what do you want to talk about"

# Shows each step of his thinking right when he does it
def show_step(step):
    steps[:] = [step]
    think()

codex.note = show_step

# ---------- Model Original: talks, knows things and writes code ----------

def show_corrected():
    global corrected
    if corrected:
        slow_print(f"(auto correct: {corrected})")
        corrected = ""

def code_answer(text):
    """What he says if the message is about code, or None."""
    global answered_live
    text = codex.straighten(text)
    if not codex.about_code(text, said[-1] if said and ends_on_question(said[-1]) else ""):
        return None
    show_corrected()  # before his thinking and his code
    reply = codex.reply(text, saved, save_memory)
    if reply is not None:
        answered_live = True
        talk.update(doing="", closer="", topic="", asked=0, waiting=None)
        codex.last["since"] = 0
    return reply

def original_respond(text):
    global question
    codex.last["since"] = codex.last.get("since", 9) + 1
    if question and re.match(r"(what|who|how|why|when|where|which|do you|can you|are you|make|tell me)", text.lower()):
        question = ""   # you asked something new instead of teaching him
    reply = None if question else code_answer(text)
    return reply if reply is not None else polish(talk_respond(text.replace("\n", " ")))

# ---------- Model Stark: a neural network that writes his own words, see stark.py ----------

def look_it_up(text):
    return knowledge_skill(text) or web_answer(text) or "i couldn't find anything about that"

def stark_code(text):
    show_corrected()
    return codex.reply(codex.straighten(text), saved, save_memory) or "i can't write that one. tell me what the program should do"

# When he decides to use a tool, these are the tools he gets
stark.tools["<web>"] = lambda text: web_answer(text) or knowledge_skill(text) or "i couldn't find anything about that"
stark.tools["<look>"] = look_it_up
stark.tools["<math>"] = lambda text: math_skill(text.lower()) or stark.do_math(text) or "i couldn't work that one out. try it like 12 * 4"
stark.tools["<code>"] = stark_code

def show_words(words):
    """Shows Stark's words while he's still thinking of the next ones."""
    global answered_live
    if not answered_live:
        show_corrected()
        answered_live = True
    live_words.append(words)
    slow_print(words, 0.008, end="")

def stark_respond(text):
    codex.last["since"] = codex.last.get("since", 9) + 1
    if codex.last["since"] < 4 or codex.make_verbs.match(codex.tidy(text)) and not codex.telling(text) or codex.looks_like_code(text) or codex.web.looks_like_html(text):   # "run it", or code you typed
        reply = code_answer(text)
        if reply is not None:
            return reply
    name_skill(text.lower())   # remembers your name for next time
    if stark.brain is None:
        note("waking up")
        think()
        steps.clear()
        stark.wake()
    if not stark.brain.place:   # a new conversation, so he starts with what Original knows about you
        if saved["name"] and saved["name"].lower() not in text.lower():
            stark.names.add(saved["name"].lower())
            stark.remind(f"my name is {saved['name'].lower()}", f"nice to meet you, {saved['name'].lower()}.")
        for key, value in list(saved["facts"].items())[-6:]:
            if key.endswith("name"):
                stark.names.add(value.lower())
                stark.remind(f"my {key.replace(' name', '').replace(chr(39) + 's', '')}'s name is {value}", f"{value}, good name.")
            else:
                stark.remind(f"my {key} is {value}", f"got it, your {key} is {value}.")
    # Something you taught Original with /teach
    taught = next((reply for asked, reply in saved["learned"] if set(clean(asked)) == set(clean(text))), None)
    if taught:
        stark.remind(text, taught)
        return polish(taught)
    # Facts about you that he hears go into Original's notes too
    facts_skill(text.lower().replace("’", "'"))
    # Only use the code tool when you ask for code, not when you say you're going to code
    asking = codex.about_code(text) or codex.make_verbs.match(codex.tidy(text)) and not codex.telling(text)
    reply = stark.reply(text.replace("\n", " "), show_words, () if asking else ("<code>",))
    if stark.last_tool in ("<web>", "<look>") and reply.lower().startswith(("i couldn't", "i don't know")):
        reply = "I looked, but I couldn't find that one. Try asking it another way."
    if stark.last_tool == "<code>":
        codex.last["since"] = 0
    if answered_live and not stark.last_tool:
        print()
        return ""
    return reply if stark.last_tool == "<code>" else polish(reply)

live_words = []   # what Stark showed while he was thinking
history = []      # the last few messages and answers, for /bad
answered_live = False   # True when the answer is already on the screen, or he showed his thinking himself

# "good what are you doing" is an answer and a question, so he reacts to the first part too
mood_reactions = {
    "good": "glad to hear it", "great": "glad to hear it", "fine": "glad to hear it", "well": "glad to hear it", "awesome": "glad to hear it",
    "happy": "love to hear it", "bad": "sorry to hear that", "sad": "sorry to hear that", "sick": "i hope you feel better soon",
    "tired": "you should get some rest", "bored": "let's fix that", "nothing": "fair enough", "nothing much": "fair enough", "not much": "fair enough",
    "yes": "", "no": "", "cool": "", "nice": "", "thanks": "anytime", "lol": "", "haha": "", "wow": "",
}

def split_mood(text):
    words = fix_typos(clean(text))
    if split_question(words)[1] or known_line(words):
        return "", text
    moods = "|".join(sorted(mood_reactions, key=len, reverse=True))
    found = re.fullmatch(rf"(?:i am |it is |doing |just |pretty |really |very |so |all |not )*({moods})(?: and| but| so)? ((?:what|how|who|where|when|why|do|does|did|are|is|can|could|would|will|have|tell) .+)", " ".join(words))
    if not found or " ".join(words).startswith(("not good", "not great", "i am not", "not so")):
        return "", text
    # Keep the question the way you typed it
    count = len(found[2].split())
    typed = text.split()
    while len(typed) > 1 and len(clean(" ".join(typed))) > count:
        typed.pop(0)
    return mood_reactions[found[1]], " ".join(typed)

def real_word(word):
    return len(word) > 3 and is_word(word) and word not in spelling.common_mistakes and not re.search(r"[^aeiou]ys$", word)

def spell_check(text):
    """Fix the typos in a message before he reads it."""
    global corrected
    corrected = ""
    if saved.get("autocorrect") is False or codex.looks_like_code(text) or codex.web.looks_like_html(text) or re.search(r"⏎|\n|https?://|www\.|[={}<>]|\w\(", text):
        return text
    if re.search(r"\b(error|exception|traceback|spell\w*)\b", text.lower()) or any(set(clean(asked)) == set(clean(text)) for asked, reply in saved["learned"]):
        return text
    fixed, changed = spelling.correct(text, usual_words, real_word)
    # Chat words like wat and ur are easy to read, so only show it for real typos
    if any(before.lower() not in same_words for before, after in changed):
        corrected = fixed
    return fixed

corrected = ""     # the last message after auto correct, or "" if it was fine
usual_words = set()

def answer(text):
    global question, corrected, answered_live
    corrected, answered_live = "", False
    if not safety_skill(text.lower()) and not question:  # when he's learning a reply, he keeps it how you typed it
        text = spell_check(text)
    reply = switch_model(text)
    mood = ""
    if not reply and saved["model"] == "stark" and not safety_skill(text.lower()):
        return stark_respond(text)
    if not reply and saved["model"] == "original" and not safety_skill(text.lower()) and not split_mood(text)[0]:
        return original_respond(text)
    if not reply and not safety_skill(text.lower()):
        mood, text = split_mood(text)
    if reply:
        question = ""
    else:
        reply = talk_respond(text)
    if mood:
        reply = f"{mood}. {reply}"
    return polish(reply)

# ---------- Commands: everything that starts with / ----------

VERSION = "1.85"  # goes up with every update: +0.10 for big ones, +0.01 for small ones

def help_command(rest):
    lines = [f"Jarvis {VERSION} commands:", ""]
    lines += [f"{usage} - {about}" for usage, about, run in commands.values()]
    return "\n".join(lines)

def model_command(name):
    if name in ("stark", "original", "codex", "classic"):
        return switch_model("model " + name)
    return switch_model("what model are you")

def codex_command(job, code=""):
    codex.last["since"] = 0
    return codex.reply(f"{job}\n{code}" if code and codex.looks_like_code(code) else job, saved, save_memory)

def lines_after(*openers):
    openers = [set(clean(opener)) for opener in openers]
    return [after for before, line, after in replies if before is None and line in openers]

def spell_command(text):
    if not text:
        return "give me something to check, like /spell i recieved it tommorow"
    fixed, changed = spelling.correct(text, usual_words, real_word)
    if not changed:
        return "that all looks right to me"
    return fixed + "\n\n" + "\n".join(f"{before} -> {after}" for before, after in changed)

def autocorrect_command(rest):
    if rest.lower() not in ("on", "off"):
        return f"auto correct is {'off' if saved.get('autocorrect') is False else 'on'}. type /autocorrect on or /autocorrect off"
    saved["autocorrect"] = rest.lower() == "on"
    save_memory()
    return f"auto correct is {rest.lower()}"

def bad_command(rest):
    """Save the last answer as a bad one, so it can become a lesson."""
    if not history:
        return "there's nothing to save yet. talk to me first, then type /bad after a bad answer"
    model = history[-1][0]
    chat = [[you, him] for name, you, him in history[-3:] if name == model]
    saved.setdefault("bad", []).append({"model": model, "version": VERSION, "chat": chat, "better": rest.strip()})
    del saved["bad"][:-200]
    save_memory()
    tip = "" if rest.strip() else ' next time you can add what i should have said, like: /bad i should have asked what game'
    return f"saved it. that's {len(saved['bad'])} bad answer{'' if len(saved['bad']) == 1 else 's'} saved. type /badlist to see them and copy them.{tip}"

def badlist_command(rest):
    found = saved.get("bad", [])
    if not found:
        return "no bad answers saved yet. type /bad right after i say something dumb"
    lines = [f"Bad answers ({len(found)}). Copy all of this:", ""]
    for number, item in enumerate(found, 1):
        lines.append(f"#{number} {item['model']} {item['version']}")
        for you, him in item["chat"]:
            lines += [f"  you: {you}", f"  {item['model']}: {him}"]
        if item["better"]:
            lines.append(f"  better: {item['better']}")
        lines.append("")
    lines.append("(type /badclear when you've sent them)")
    return "\n".join(lines)

def badclear_command(rest):
    saved["bad"] = []
    save_memory()
    return "cleared the bad answers"

def joke_command(rest):
    joke = pick(lines_after("tell me a joke", "tell me a funny joke", "tell me a computer joke", "tell me a school joke", "tell me an animal joke", "make me laugh", "say a joke"))
    said.append(joke)
    talk.update(waiting=None, doing="", closer="")
    return joke

def fact_command(rest):
    return pick(lines_after("tell me a fact", "tell me a fun fact", "tell me another fact", "tell me a random fact", "tell me an animal fact", "tell me a food fact"))

def math_command(problem):
    return math_skill(problem.lower()) or "give me some math, like /math 12 * 4"

def define_command(word):
    found = look_up(word.lower())
    if found:
        return describe(found)
    return f"i don't know \"{word}\"" if word else "give me a word, like /define quasar"

def search_command(thing):
    if not thing:
        return "tell me what to search, like /search messi"
    return web_answer(thing, thing) or f"i couldn't find anything about \"{thing}\""

def capital_command(place):
    return (knowledge_skill("capital of " + place) if place else None) or "give me a country or state, like /capital japan"

def name_command(name):
    if name and re.fullmatch(r"[^\W\d_][\w' -]{0,29}", name):
        saved["name"] = name[:1].upper() + name[1:]
        save_memory()
        return f"got it, you're {saved['name']}"
    return f"you're {saved['name']}" if saved["name"] else "tell me your name, like /name Sam"

def me_command(rest):
    lines = [f"your name: {saved['name']}"] if saved["name"] else []
    lines += [f"your {key}: {value}" for key, value in saved["facts"].items()]
    if saved["likes"]:
        lines.append("you like: " + ", ".join(saved["likes"]))
    lines += [f"you taught me: {asked} = {reply}" for asked, reply in saved["learned"]]
    return "Here's what I know about you:\n\n" + "\n".join(lines) if lines else "nothing yet, tell me something about you"

def teach_command(rest):
    asked, _, reply = (part.strip() for part in rest.partition("="))
    if not clean(asked) or not reply:
        return fact("do it like this: /teach who is the best = me")
    teach(asked, reply)
    return fact(f"got it, when you say \"{asked}\" I'll say \"{reply}\"")

def forget_command(thing):
    thing = thing.lower().replace("’", "'")
    if not thing:
        return "tell me what to forget, like /forget favorite player. /me shows what i know"
    if thing in ("name", "my name") and saved["name"]:
        saved["name"] = ""
    elif thing in saved["facts"] or "favorite " + thing in saved["facts"]:
        saved["facts"].pop(thing if thing in saved["facts"] else "favorite " + thing)
    elif thing in saved["likes"]:
        saved["likes"].remove(thing)
    elif any(set(clean(asked)) == set(clean(thing)) for asked, reply in saved["learned"]):
        unlearn(thing)
    else:
        return f"i don't have anything saved for \"{thing}\". /me shows what i know"
    stark.forget()
    save_memory()
    return f"okay, i forgot \"{thing}\""

def reset_command(rest):
    if rest.lower() != "yes":
        return "this wipes your name, your facts and everything you taught me. type /reset yes if you're sure"
    return forget_skill("forget everything")

# To add a command: "/name": (how to type it, what it does, the function that runs it)
commands = {
    "/help": ("/help", "show this list", help_command),
    "/model": ("/model stark", "switch model (original or stark)", model_command),
    "/original": ("/original", "switch to Original, he chats, knows things and writes code", lambda rest: model_command("original")),
    "/stark": ("/stark", "switch to Stark, a real AI that writes his own words", lambda rest: model_command("stark")),
    "/run": ("/run", "run the code he just made", lambda rest: codex_command("run it", rest)),
    "/fix": ("/fix", "fix the code", lambda rest: codex_command("fix it", rest)),
    "/explain": ("/explain", "explain the code", lambda rest: codex_command("explain it", rest)),
    "/challenge": ("/challenge", "get a coding challenge", lambda rest: codex_command("challenge")),
    "/joke": ("/joke", "hear a joke", joke_command),
    "/fact": ("/fact", "hear a random fact", fact_command),
    "/define": ("/define quasar", "look up a word", define_command),
    "/search": ("/search messi", "search the web", search_command),
    "/capital": ("/capital japan", "find a capital city", capital_command),
    "/math": ("/math 12 * 4", "do some math", math_command),
    "/time": ("/time", "what time it is", lambda rest: time_skill("what time is it")),
    "/date": ("/date", "what day it is", lambda rest: time_skill("what day is it")),
    "/flip": ("/flip", "flip a coin", lambda rest: luck_skill("flip a coin")),
    "/roll": ("/roll", "roll a dice", lambda rest: luck_skill("roll a dice")),
    "/topics": ("/topics", "what Original likes to talk about", lambda rest: "Things I like to talk about:\n\n" + ", ".join(sorted(topics))),
    "/spell": ("/spell i recieved it", "check your spelling", spell_command),
    "/autocorrect": ("/autocorrect off", "turn auto correct on or off", autocorrect_command),
    "/name": ("/name Sam", "tell me your name", name_command),
    "/bad": ("/bad what he should have said", "save my last answer as a bad one, so i can learn from it", bad_command),
    "/badlist": ("/badlist", "see the bad answers you saved, to copy and send", badlist_command),
    "/badclear": ("/badclear", "clear the saved bad answers", badclear_command),
    "/me": ("/me", "see everything I know about you", me_command),
    "/teach": ("/teach hi = hey boss", "teach me what to say", teach_command),
    "/forget": ("/forget favorite player", "make me forget one thing", forget_command),
    "/reset": ("/reset", "make me forget everything", reset_command),
    "/clear": ("/clear", "clear the screen", lambda rest: "\033[2J\033[H"),
    "/version": ("/version", "which version I am", lambda rest: f"Jarvis {VERSION}, model {saved['model']}"),
}

def run_command(text):
    name, _, rest = re.sub(r"^/\s+", "/", text).partition(" ")
    name = {"/codex": "/original", "/classic": "/original"}.get(name.lower(), name.lower())   # the old models live in original now
    if name not in commands:
        close = get_close_matches(name, commands, 1, 0.6)
        return f"i don't know {name}. " + (f"did you mean {close[0]}?" if close else "type /help to see what i can do")
    return commands[name][2](rest.strip())

learn(conversations)
known_words = set(word_counts)
for info in topics.values():
    known_words.update(info["words"])
load_knowledge()
codex.load_library()
load_memory()
if saved["model"] != "stark":
    saved["model"] = "original"   # classic and codex are part of original now
known_words.update(word_counts)
usual_words.update(word for word in word_counts if word_counts[word] > 3)
for program in codex.programs + codex.web.pages:
    usual_words.update(program["words"] + clean(program["name"]))
coding_words = " ".join([way for how in codex.recipes + codex.web.hows for way in how["ways"]] + [word for lesson in codex.lessons for word in lesson["words"]]
                        + list(codex.words) + list(codex.web.facts) + list(codex.web.tags) + list(codex.web.css) + codex.useful_modules + dir(codex.builtins) + dir(str) + dir(list) + dir(dict) + dir(random) + dir(time))
spelling.load(list(known_words) + list(usual_words) + list(countries) + re.findall(r"[a-z]+", coding_words.lower()))

if saved["model"] == "stark":
    slow_print(f"Hi, I'm Jarvis Model Stark {VERSION}, a real neural network, just a small one. I write my own words, so I get things wrong sometimes\nWhat's on your mind?")
else:
    slow_print(f"Hi, I'm Jarvis Model Original {VERSION}, I chat, look things up, and write Python and websites\nHow can I help you today?")
    slow_print("(say \"model stark\" to talk to my new AI)")
slow_print("(type /help to see my commands)")
if saved["name"]:
    slow_print(f"Welcome back, {saved['name']}!")

while True:
    typed = input("\n>...")
    if codex.needs_more(typed):
        typed = codex.read_block(typed)
    user_input = typed.strip()   # ⏎ is how the page sends a new line

    # Commands like /help
    if user_input.startswith("/"):
        reply = run_command(user_input)
        if user_input.lower() == "/clear":
            print(reply, end="", flush=True)
        elif "\n" in reply:
            slow_print(reply, 0.003)  # lists print faster
        else:
            slow_print(polish(reply))
        continue

    if not user_input:
        continue

    messages.append(user_input)
    steps.clear()
    searched = False
    live_words.clear()
    reply = answer(user_input)
    history.append((saved["model"], user_input, polish(reply) if reply else "".join(live_words).strip()))
    del history[:-6]
    if saved["model"] == "original" and not answered_live and not searched and not safety_skill(user_input.lower()):
        think()
    if corrected:
        slow_print(f"(auto correct: {corrected})")
    if reply:
        slow_print(reply, 0.003 if "\n" in reply else 0.02)
