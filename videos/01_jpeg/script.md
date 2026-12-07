# Narration script

_Generated from `scene.py` by toolkit/export_script.py — edit the scene file, not this._

## Hook

Take a photo with your phone. The camera captures about twelve million pixels, and each one stores three numbers: how much red, green, and blue.

That's roughly thirty-six megabytes of raw numbers. Yet the file saved to your gallery is around three. Over ninety percent of the data is just... gone. And you can't tell.

Where did it go? The answer is one of the loveliest ideas in mathematics: any picture can be rewritten as a sum of waves.

## PixelsAreNumbers

First, what is a picture, really? Zoom in far enough, and it's a grid of tiny coloured squares.

To keep things simple, we'll look only at brightness, which is the part JPEG treats most carefully. Each square becomes a number, from zero for black, up to two hundred and fifty-five for white.

JPEG chops the whole image into blocks of eight by eight pixels, and deals with each block entirely on its own.

So everything we need to understand happens inside this one little grid of sixty-four numbers.

## WavesBuildRow

Let's simplify even further, and take a single row of eight pixels. Plotted as heights, it's a jagged little skyline.

Now for the key move. Instead of describing this row pixel by pixel, we'll describe it as a mix of cosine waves.

The first wave is perfectly flat: it just captures the average brightness. The next sways once across the row. The next sways twice, and so on, eight waves in all.

Scale each wave by just the right amount, then add them up. One wave. Two. Three. And with all eight, we land exactly on the original row.

Those eight amounts are called the discrete cosine transform. Same information, different language. Not, how bright is each pixel, but, how much of each wave.

## BasisTiles

In two dimensions, the same trick works with patterns. Take a wave going across, multiply it by a wave going down, and you get a little tile like this.

There are sixty-four of these tiles. Smooth ones up in the top-left corner, and finer and finer checkerboards toward the bottom right.

And here's the remarkable part: every eight by eight block, any block at all, is just a weighted mix of these sixty-four tiles.

## ThrowAway

Now look at the actual weights for our block. A few numbers in the top-left are big. Nearly everything else is tiny.

That's because real photos are mostly smooth. Sharp, pixel-to-pixel flicker is rare, and our eyes are bad at noticing it anyway.

So JPEG does something bold. It divides each weight by a step size, with bigger steps for the finer patterns, and rounds to the nearest whole number. Small weights simply become zero.

Fifty-four of the sixty-four numbers are now zero. Can we really rebuild our block from what's left? Let's add the tiles back in, biggest first.

One tile gives a flat grey. Three, and the edge of the sun appears. Six. Ten. And now it's very hard to tell from the original.

## QualitySlider

That quality slider you see when saving an image? It just sets how coarse the rounding is. Push it too far, and you get the blocky eight by eight squares you've definitely seen in an over-shared meme.

## ZigZag

One last trick. Read the rounded grid in a zigzag, from the smoothest pattern to the finest.

The few nonzero numbers bunch up at the front, followed by a long tail of zeros.

And a run of zeros is almost free to store. You just write: and then, forty-nine zeros.

So that's the whole recipe. Cut the image into blocks. Rewrite each block as waves. Round away what your eye won't miss. And pack up the zeros.

## Outro

This idea, describe a signal by its frequencies, then drop the ones that don't matter, is everywhere. MP3s do it to music. Video calls do it thirty times a second.

So the next time you snap a photo, remember: what your phone really saves isn't a grid of pixels. It's a recipe of waves.

---
659 words ≈ 4.4 min at 150 wpm
