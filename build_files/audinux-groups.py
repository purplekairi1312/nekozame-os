#!/usr/bin/env python3
"""the music production checklist's groups (audinux-catalog.sh): adds a fifth column to
catalog.tsv, the plugin's group in nekozame Setup's Music tab. By rules on the name and
summary first, then on the package's description; the ones they get wrong, by hand.
   audinux-groups.py CATALOG DESCRIPTIONS > catalog-with-groups.tsv
DESCRIPTIONS: repoquery's "@@name<TAB>url" lines, each followed by its description."""
import re
import sys

# first rule that matches wins; matched on "name summary" first, then on the description
RULES = [
    ("Tools & Apps", r"\bdaw\b|workstation|multitrack|plugin host|audio plugin host|patchbay|\bjack\b (control|patch)|notation|score editor|tab editor|ear training|music theory|metronome|livecod|programming|\bide\b|development environment|video|vj\b|visual|realtime system|latency|sysex|clip launcher|patch manager|scarlett|wiimote|shazam|soundboard|whiteboard|recorder\b|\bmidi\b(?!.*synth)|sequencer|tracker"),
    ("Guitar & Bass", r"guitar|bass (pre)?amp|bass preamp|amp(lifier)? sim|cabinet|cabsim|\bir.file|impulse response loader|pedal|overdrive|fuzz|tube (amp|screamer|pre)|valve|\bnam\b|neural amp|^gx|tonestack|\bwah\b|rakarrack|tube ?screamer|big ?muff|\brat\b|\bds-?1\b|\bsd-?1\b|preamp|amp\b"),
    ("Drums & Samplers", r"drum|sampler|sample player|\bkick\b|percussion|\bsfz\b|soundfont|\bsf2\b|groovebox|beat ?box|rompler|sample library"),
    ("Synths", r"synth|oscillat|organ|piano|rhodes|wurli|clavinet|\bfm\b|wavetable|chiptune|sound ?chip|\bopl|ym2|\bsid\b|303|\bvl-?tone|instrument|polyphon|physical model|string machine|sitar"),
    ("Mixing & Mastering", r"\beq\b|equali[sz]|compress|limiter|master|meter|loudness|analy[sz]|spectrum|scope|noise gate|\bgate\b|de-?ess|channel strip|dynamics|stereo (balance|width|image)|\bbalance\b|mixer|\bgain\b|tuner|clipper|lufs|noise (reduc|remov|repel)|denois|speech enhance|podcast|ambisonic|spatial"),
    ("Effects", r"reverb|verb\b|delay|echo|chorus|flang|phaser|tremolo|vibrato|rotary|leslie|modulat|distort|satur|bitcrush|crush|glitch|granular|filter|pitch|octav|whammy|vocoder|harmoni|autotune|vocal|\blfo\b|stutter|tape|lo-?fi|shimmer|freez|chopp|slic|stretch|convol|effect|\bfx\b|time ?warp|reverse"),
]
# the ones the rules get wrong, by hand
OVERRIDES = {
    **dict.fromkeys("dfzitarev1 reevr sg-323 dm-repeat filtr fire satordist satordist2 time12 wstd-crshr wstd-fldr thekissofshame airwin2rack airwindows caps-lv2 dpf-plugins swh-lv2 tap-lv2 zplugins gate12 BJumblr BOops BSlizr vocodersynth".split(), "Effects"),
    **dict.fromkeys("lsp-plugins zl-ecomp zl-inflator zl-lmakeup zl-lmatch zl-split zl-warm noise-repellent noise-suppression-for-voice ToneShiftEQ aweight xfade.lv2 stereoroute.lv2 subhoofer".split(), "Mixing & Mastering"),
    **dict.fromkeys("azr3-jack vaporizer2 simple106 fm1-emu ripplerx gearmulator actuate audibleplanets xenos ts-m1n3 xmonk".split(), "Synths"),
    **dict.fromkeys("ChowKick onetrick-simian2 sickbeatbetty floe giada vmpc samplecat".split(), "Drums & Samplers"),
    **dict.fromkeys("ampforge rustortion neuralrack guitarmidi".split(), "Guitar & Bass"),
    **dict.fromkeys("mandelbulber2 mapmap radiance splash vimix openboard nanoinvaders qlcplus sound2light processing nodebox glslplugin projectM-mao-SDL projectM-mao-alsa projectM-mao-jack projectM-mao-pulseaudio projectM-sdl-mao ansiedad-rust hydra-rust ibniz ibniz-rust".split(), "Other"),
}
def group(name, summary, description=""):
    if name in OVERRIDES:
        return OVERRIDES[name]
    for text in (f"{name} {summary}", description):
        s = text.lower()
        for g, rx in RULES:
            if re.search(rx, s):
                return g
    return "Other"


def main(catalog, descriptions):
    desc, cur = {}, None
    for line in open(descriptions, errors="replace"):
        if line.startswith("@@"):
            cur = re.split(r"\t|\\t", line[2:])[0].strip()
            desc[cur] = ""
        elif cur:
            desc[cur] += " " + line.strip()
    for line in open(catalog):
        name, fmt, pkgs, summary = line.rstrip("\n").split("\t")[:4]
        d = " ".join(desc.get(p, "") for p in [name] + pkgs.split())[:600]
        print("\t".join([name, fmt, pkgs, summary, group(name, summary, d)]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
