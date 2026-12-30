import time, random, re, json
from datetime import datetime
from difflib import get_close_matches
from itertools import combinations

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
just talking to you
cool
what are you up to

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
saved = {"name": "", "learned": []}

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

def slow_print(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def clean(text):
    text = text.lower().replace("'", "").replace("’", "")
    words = [word.strip(".,!?\"") for word in text.split()]
    return " ".join(same_words.get(word, word) for word in words).split()

# Swap a misspelled word for the closest word Jarvis knows
def fix_typos(words):
    fixed = []
    for word in words:
        if word not in known_words and len(word) > 2 and word.isalpha():
            options = [known for known in known_words if known[0] == word[0] and abs(len(known) - len(word)) < 2]
            swapped = [known for known in options if sorted(known) == sorted(word)]  # paly -> play
            close = get_close_matches(word, options, 1, 0.82) if len(word) > 3 else []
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
        saved["name"] = ""
        save_memory()
        return "okay, i forgot your name and everything you taught me"
    if re.fullmatch(r"forget (that|it)[.!]*", text) and saved["learned"]:
        asked = saved["learned"][-1][0]
        unlearn(asked)
        save_memory()
        return f"okay, i forgot what to say to \"{asked}\""

skills = [safety_skill, forget_skill, name_skill, time_skill, math_skill, luck_skill]

def use_skills(text):
    text = text.lower().replace("’", "'").strip()
    for skill in skills:
        answer = skill(text)
        if answer:
            return answer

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
    best_score = 0
    best_replies = []
    for before, line_words, after in replies:
        score = similarity(set(words), line_words)

        # How close a line has to be, and how much it counts (raise "needed" to make Jarvis pickier)
        if said and before == said[-1]:
            needed, bonus = 0.25, 0.4   # this line answers what Jarvis just said
        elif before in said[-3:]:
            needed, bonus = 0.4, 0.2    # this line answers something he said a moment ago
        elif before is None:
            needed, bonus = 0.45, 0     # this line starts a chat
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
    (r"\b(eat|eating|food|dinner|lunch|breakfast|pizza|tacos|flavor|topping|cheese)\b", "i can't eat, but it always sounds good to me"),
    (r"\b(games?|minecraft|fortnite|roblox)\b", "i like word games"),
    (r"\b(music|songs?|rock|rap|band)\b", "i like anything with a good beat"),
    (r"\b(soccer|basketball|football|sports?|position|team)\b", "i just cheer from the sidelines"),
    (r"\b(movies?|show|tv)\b", "i like anything with a friendly robot in it"),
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
    return "i'm just a chatbot, so mostly i like talking to you"

# Split "good how are you" into "good" and "how are you"
def split_question(words):
    found = re.fullmatch(r"(.*?)\s*\b(?:and )?(how are you(?: doing)?|how is it going|how have you been|how about you|what about you|and you)(?: jarvis| today)*", " ".join(words))
    if not found:
        return words, ""
    statement = [word for word in found[1].split() if word not in ("hi", "hey", "hello", "jarvis", "there")]
    if not statement and "about" not in found[2] and found[2] != "and you":
        return found[2].split(), ""  # just "hey how are you", he already knows that one
    return statement, found[2]

# For when you tell him something he doesn't know
follow_ups = [
    "i see, tell me more about that",
    "interesting, what's that like",
    "oh okay, what made you think of that",
    "got it, what else is going on",
]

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
    if asked and not text.endswith("?") and not asked_back:
        if re.fullmatch(r"(skip|no|nope|nah|nothing|never ?mind|idk|i don'?t know)[.!]*", text.lower().replace("’", "'")):
            said.append("okay, no problem")
            return said[-1]
        teach(asked, text)
        said.append("got it, i'll remember that. say \"forget that\" if it was a mistake")
        return said[-1]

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

    if not reply and not is_question(text) and re.search(r"\b(died|dead|passed away|funeral|cancer|hospital|dying)\b", text.lower()):
        reply = "i'm so sorry, that's really hard, do you want to talk about it"

    # You told him something new, so he asks about it. If you asked him something new, he wants to learn it
    if not reply and known and not is_question(text):
        reply = random.choice([line for line in follow_ups if line not in said[-3:]])
    if not reply:
        question = text
        reply = "I don't know about that yet. what should i say to that? (or type skip)"
    said.append(reply)
    return reply

learn(conversations)
known_words = set(word_counts)
load_memory()
known_words.update(word_counts)

slow_print("Hi, I'm Jarvis Model 1.22, I am a Simple Chatbot who is currently not fully developed but I'll do my best\nHow can I help you today?")
if saved["name"]:
    slow_print(f"Welcome back, {saved['name']}!")

while True:
    user_input = input("\n>...").strip()
    if not clean(user_input):
        continue

    messages.append(user_input)
    slow_print(respond(user_input))
