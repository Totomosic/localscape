package org.localscape.nylocas.mage;

import org.junit.Test;
import org.localscape.nylocas.mage.MageStrategy.*;

import static org.junit.Assert.*;
import static org.localscape.nylocas.mage.MageStrategy.tile;

public class MageStrategyTwoCleanupTest
{
    private final MageStrategy mage = new MageStrategy();
    private final Room room = new Room();
    private int key;

    public MageStrategyTwoCleanupTest()
    {
        room.configureStrategy(2);
        room.wave = 31;
        room.spawns[28] = 200;
        room.spawns[29] = 208;
        room.spawns[30] = 216;
        room.spawns[31] = 224;
        room.player = tile(3296, 4249);
    }

    private Crab split(Style style, int x, int y)
    {
        Crab crab = new Crab(++key, key, 230, 31, Lane.SPLIT, (char) 0, false, style, tile(x, y));
        crab.pendingDamage = 0;
        room.crabs.add(crab);
        return crab;
    }

    private Crab eastThirty()
    {
        Crab crab = new Crab(++key, key, 216, 30, Lane.EAST, 'N', true, Style.MAGIC, tile(3300, 4249));
        crab.pendingDamage = 0;
        room.crabs.add(crab);
        return crab;
    }

    private void eastDead()
    {
        Crab east = eastThirty();
        east.hp = 0;
        east.dying = true;
    }

    @Test public void castsDuringTheShortPhaseAfterObservedEastThirtyDeath()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        Crab magic = split(Style.MAGIC, 3295, 4247);
        assertSame(magic, mage.decide(room, 250).target);
    }

    @Test public void switchesAtTheExpiryAnimationInsteadOfWaitingForRemoval()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3295, 4247).partnerNulled = true;
        assertSame(melee, mage.decide(room, 251).target);
    }

    @Test public void earlyWaveTwentyEightKillsStillUseTheActualExpiryClock()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        Crab magic = split(Style.MAGIC, 3295, 4247);
        assertSame(magic, mage.decide(room, 250).target);
        assertSame(melee, mage.decide(room, 251).target);
    }

    @Test public void clearsTheLastViableMeleeBeforeMagic()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3295, 4247);
        assertSame(melee, mage.decide(room, 252).target);
        melee.hp = 0;
        melee.dying = true;
        assertEquals(Weapon.EYE, mage.decide(room, 252).weapon);
    }

    @Test public void coveredAndPersonalNullMeleesAllowMagic()
    {
        eastDead();
        Crab covered = split(Style.MELEE, 3296, 4250);
        covered.pendingDamage = covered.hp;
        split(Style.MELEE, 3297, 4249).nulled = true;
        Crab magic = split(Style.MAGIC, 3295, 4247);
        assertSame(magic, mage.decide(room, 252).target);
    }

    @Test public void unreachableMeleeAllowsReadyMagic()
    {
        eastDead();
        Crab expired = new Crab(++key, key, 209, 30, Lane.SPLIT, (char) 0,
            false, Style.MELEE, tile(3281, 4248));
        expired.pendingDamage = 0;
        room.crabs.add(expired);
        Crab magic = split(Style.MAGIC, 3295, 4247);
        assertSame(magic, mage.decide(room, 252).target);
    }

    @Test public void shortMagicPhaseFallsBackToUsefulMeleeWhenMagicIsAbsent()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        assertSame(melee, mage.decide(room, 250).target);
    }

    @Test public void equallyAvailableSharedMagicPrefersTheSouthWithoutPartnerControl()
    {
        eastDead();
        split(Style.MAGIC, 3296, 4250);
        Crab south = split(Style.MAGIC, 3296, 4246);
        assertNull(room.rangerPosition);
        assertSame(south, mage.decide(room, 252).target);
    }

    @Test public void expiryReplacesAnOrdinaryEyeApproachDuringCooldown()
    {
        eastDead();
        room.ready = 253;
        split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3296, 4246);
        assertEquals(Style.MELEE, mage.decide(room, 250).weapon.style);
        assertEquals(Style.MELEE, mage.decide(room, 251).weapon.style);
    }

    private void confirmedPostEastMagic(Crab magic, int tick)
    {
        Decision cast = mage.decide(room, tick);
        assertSame(magic, cast.target);
        mage.attacked(cast, tick + 1, tick);
        room.ready = tick + Weapon.EYE.cooldown;
    }

    @Test public void handsTheLastMageBackAfterOneConfirmedCastWhenFreshMeleesPileUp()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        confirmedPostEastMagic(magic, 244);
        magic.ownHitUntil = 0;
        assertSame(melee, mage.decide(room, 247).target);
    }

    @Test public void keepsOneUsefulPostEastMagicAttackBeforeEarlyHandoff()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        assertSame(magic, mage.decide(room, 244).target);
    }

    @Test public void preservesTheMagicWindowWhenSeveralMagesRemain()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        split(Style.MAGIC, 3296, 4252);
        confirmedPostEastMagic(magic, 244);
        magic.ownHitUntil = 0;
        assertEquals(Style.MAGIC, mage.decide(room, 247).weapon.style);
    }

    @Test public void noMagicAllowsAnImmediateSafeMultiMeleeDinh()
    {
        eastDead();
        room.specialEnergy = 500;
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4250);
        mage.decide(room, 244); // The ordinary candidate census latches the handoff.
        Decision sweep = mage.decide(room, 245);
        assertEquals(Weapon.DINH, sweep.weapon);
        assertTrue(sweep.special);
    }

    @Test public void earlyHandoffNeverNullsTheHandedBackMagicWithDinh()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4250);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        confirmedPostEastMagic(magic, 244);
        magic.ownHitUntil = 0;
        room.specialEnergy = 500;
        Decision melee = mage.decide(room, 247);
        assertEquals(Style.MELEE, melee.weapon.style);
        assertNotEquals(Weapon.DINH, melee.weapon);
    }

    @Test public void lethalAndOwnNullMagesDoNotProlongTheMagicWindow()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        Crab lethal = split(Style.MAGIC, 3296, 4246);
        lethal.pendingDamage = lethal.hp;
        split(Style.MAGIC, 3297, 4246).nulled = true;
        assertSame(melee, mage.decide(room, 244).target);
    }

    @Test public void oneAvailableMeleeKeepsTheShortMagicWindow()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        confirmedPostEastMagic(magic, 244);
        magic.ownHitUntil = 0;
        assertSame(magic, mage.decide(room, 247).target);
    }

    @Test public void aGapBeforeWaveThirtyOneDoesNotAbandonItsUpcomingMagic()
    {
        eastDead();
        room.wave = 30;
        room.spawns[31] = -1;
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        assertEquals(Style.MELEE, mage.decide(room, 244).weapon.style);
        room.wave = 31;
        room.spawns[31] = 245;
        Crab magic = split(Style.MAGIC, 3296, 4246);
        assertSame(magic, mage.decide(room, 245).target);
    }

    @Test public void anEarlyHandoffReturnsToMagicWhenMeleeIsExhausted()
    {
        eastDead();
        Crab first = split(Style.MELEE, 3296, 4250);
        Crab second = split(Style.MELEE, 3298, 4251);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        confirmedPostEastMagic(magic, 244);
        magic.ownHitUntil = 0;
        assertEquals(Style.MELEE, mage.decide(room, 247).weapon.style);
        first.hp = second.hp = 0;
        first.dying = second.dying = true;
        assertSame(magic, mage.decide(room, 248).target);
    }

    @Test public void doesNotChaseMagicWhoseFirstCastWouldMissTheExpiryBoundary()
    {
        eastDead();
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3310, 4249);
        assertSame(melee, mage.decide(room, 250).target);
    }

    private Crab competingLastMagic()
    {
        eastDead();
        split(Style.MELEE, 3296, 4250);
        split(Style.MELEE, 3298, 4251);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        confirmedPostEastMagic(magic, 233);
        magic.ownHitUntil = 0;
        return magic;
    }

    @Test public void keepsMagicInTheEarlierCleanupWindowDespiteTheBacklog()
    {
        Crab magic = competingLastMagic();
        assertSame(magic, mage.decide(room, 236).target);
    }

    @Test public void keepsMagicThroughTheTickBeforeTheFinalEight()
    {
        Crab magic = competingLastMagic();
        assertSame(magic, mage.decide(room, 242).target);
    }

    @Test public void beginsTheBacklogHandoffAtTheFinalEightTickBoundary()
    {
        competingLastMagic();
        assertEquals(Style.MELEE, mage.decide(room, 243).weapon.style);
    }

    @Test public void cooldownCanAimForTheFinalEightTickBoundary()
    {
        competingLastMagic();
        room.ready = 243;
        assertEquals(Style.MELEE, mage.decide(room, 241).weapon.style);
    }

    @Test public void actualThirtyDoesNotLatchTheEarlyHandoffEvenInTheFinalEight()
    {
        competingLastMagic();
        room.wave = 30;
        room.spawns[31] = -1;
        assertEquals(Style.MAGIC, mage.decide(room, 247).weapon.style);
    }

    private Room sharedDinhRoom()
    {
        Room r = new Room();
        r.configureStrategy(2);
        r.wave = 31;
        r.spawns[28] = 220;
        r.spawns[29] = 240;
        r.spawns[30] = 254;
        r.spawns[31] = 268;
        r.ready = 297;
        r.specialEnergy = 600;
        r.player = tile(3298, 4246);
        r.observePartner(tile(3295, 4248), 298);
        for (int i = 0; i < 3; i++)
        {
            Crab c = new Crab(i + 1, i + 1, 275, 31, Lane.SPLIT, (char) 0,
                false, i == 2 ? Style.MAGIC : Style.MELEE,
                i == 0 ? tile(3301, 4245) : i == 1 ? tile(3300, 4245) : tile(3297, 4245));
            c.pendingDamage = 0;
            r.crabs.add(c);
        }
        return r;
    }

    @Test public void handbackRetainsTheVerifiedSingleMageDinhHandoff()
    {
        assertTrue(mage.decide(sharedDinhRoom(), 297).special);
    }

    @Test public void handbackDinhStillProtectsMagicWithoutPromptRangerService()
    {
        Room r = sharedDinhRoom();
        r.partnerReady = 300;
        assertFalse(mage.decide(r, 297).special);
    }

    @Test public void shortMagicCooldownKeepsItsMagicApproach()
    {
        eastDead();
        room.ready = 250;
        room.rangerPosition = tile(3291, 4248);
        split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3296, 4246);
        assertEquals(Style.MAGIC, mage.decide(room, 248).weapon.style);
    }

    @Test public void delayedWaveThirtyOneDoesNotDelayTheExpirySwitch()
    {
        eastDead();
        room.wave = 30;
        room.spawns[31] = -1;
        Crab melee = split(Style.MELEE, 3296, 4250);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        assertSame(magic, mage.decide(room, 250).target);
        assertSame(melee, mage.decide(room, 251).target);
    }

    @Test public void anUnseenEastParentAndMissingWaveClockDoNotBlockUsefulWork()
    {
        room.spawns[28] = -1;
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3296, 4246);
        assertSame(melee, mage.decide(room, 250).target);
    }

    @Test public void lethalEastFlightHasNotStartedTheMagicPhase()
    {
        Crab east = eastThirty();
        east.pendingDamage = east.hp;
        Crab melee = split(Style.MELEE, 3296, 4250);
        split(Style.MAGIC, 3296, 4246);
        assertSame(melee, mage.decide(room, 250).target);
    }

    @Test public void preservesEastThirtyRequiredOpening()
    {
        Crab east = eastThirty();
        Crab melee = split(Style.MELEE, 3296, 4250);
        assertSame(east, mage.decide(room, 240).target);
        assertNotSame(melee, mage.decide(room, 240).target);
    }

    @Test public void preservesEastThirtyOneRequiredLaneMagic()
    {
        eastDead();
        Crab east = new Crab(++key, key, 244, 31, Lane.EAST, 'N', false,
            Style.MAGIC, tile(3300, 4249));
        east.pendingDamage = 0;
        room.crabs.add(east);
        split(Style.MELEE, 3296, 4250);
        assertSame(east, mage.decide(room, 251).target);
    }

    @Test public void originalStrategyKeepsItsPartnerNullMagicPriority()
    {
        room.configureStrategy(1);
        eastDead();
        split(Style.MELEE, 3296, 4250);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        magic.partnerNulled = true;
        assertSame(magic, mage.decide(room, 252).target);
    }

    @Test public void dimmedMeleeDoesNotDisplaceFreshMagic()
    {
        eastDead();
        Crab dimmed = new Crab(++key, key, 208, 29, Lane.SPLIT, (char) 0, false,
            Style.MELEE, tile(3296, 4250));
        dimmed.pendingDamage = 0;
        room.crabs.add(dimmed);
        Crab magic = split(Style.MAGIC, 3296, 4246);
        assertSame(magic, mage.decide(room, 252).target);
    }
}
