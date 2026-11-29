package org.localscape.nylocas.mage;

import org.junit.Test;
import org.localscape.nylocas.mage.MageStrategy.*;

import static org.junit.Assert.*;
import static org.localscape.nylocas.mage.MageStrategy.tile;

public class MageStrategyTwoLastMeleeRouteTest
{
    private final MageStrategy mage = new MageStrategy();
    private final Room room = new Room();
    private int key;

    public MageStrategyTwoLastMeleeRouteTest()
    {
        room.configureStrategy(2);
        room.wave = 31;
        room.spawns[28] = 200;
        room.spawns[29] = 208;
        room.spawns[30] = 216;
        room.spawns[31] = 224;
        room.player = tile(3296, 4249);
        room.ready = 252;
    }

    private Crab small(Style style, int x, int y)
    {
        Crab c = new Crab(++key, key, 240, 31, Lane.SPLIT, (char) 0, false, style, tile(x, y));
        c.pendingDamage = 0;
        room.crabs.add(c);
        return c;
    }

    private Crab remoteMeleeAndReadyMagic()
    {
        Crab red = small(Style.MELEE, 3290, 4251);
        small(Style.MAGIC, 3296, 4246);
        return red;
    }

    @Test public void shootsReadySharedMagicInsteadOfWalkingToTheOnlyFreshMelee()
    {
        remoteMeleeAndReadyMagic();
        assertEquals(Style.MAGIC, mage.decide(room, 252).weapon.style);
    }

    @Test public void readyMagicCanSaveMovementEvenWhenBothRequestsCouldLaunchThisCycle()
    {
        Crab red = remoteMeleeAndReadyMagic();
        red.point = tile(3296, 4251);
        assertEquals(Style.MAGIC, mage.decide(room, 252).weapon.style);
    }

    @Test public void keepsAReadyAdjacentLastMelee()
    {
        Crab red = remoteMeleeAndReadyMagic();
        red.point = tile(3296, 4250);
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void aSecondOwnNullMeleeStillCountsAgainstParking()
    {
        remoteMeleeAndReadyMagic();
        small(Style.MELEE, 3292, 4251).nulled = true;
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void aNonlethalFlightOnAnotherMeleeStillCountsAgainstParking()
    {
        remoteMeleeAndReadyMagic();
        Crab red = small(Style.MELEE, 3292, 4251);
        red.pendingDamage = red.hp - 1;
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void anUnknownFlightOnAnotherMeleeStillCountsAgainstParking()
    {
        remoteMeleeAndReadyMagic();
        Crab red = small(Style.MELEE, 3292, 4251);
        red.pendingDamage = -1;
        red.ownHitUntil = 260;
        red.ownHitHp = red.hp;
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void aKnownLethalSecondMeleeDoesNotBlockTheSingleMeleeRoute()
    {
        remoteMeleeAndReadyMagic();
        Crab red = small(Style.MELEE, 3292, 4251);
        red.pendingDamage = red.hp;
        assertEquals(Style.MAGIC, mage.decide(room, 252).weapon.style);
    }

    @Test public void aDyingFreshParentStillHasChildrenToRelease()
    {
        remoteMeleeAndReadyMagic();
        Crab parent = new Crab(++key, key, 240, 30, Lane.EAST, 'N', true, Style.MAGIC, tile(3300, 4249));
        parent.hp = 0;
        parent.dying = true;
        room.crabs.add(parent);
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void cooldownKeepsMeleeIfItCanReachContactByTheSameReadyTick()
    {
        remoteMeleeAndReadyMagic();
        room.ready = 255;
        assertEquals(Style.MELEE, mage.decide(room, 252).weapon.style);
    }

    @Test public void cooldownTakesMagicIfTheNextReadyCastIsEarlierThanContact()
    {
        Crab red = remoteMeleeAndReadyMagic();
        red.point = tile(3285, 4248);
        room.ready = 253;
        assertEquals(Style.MAGIC, mage.decide(room, 252).weapon.style);
    }

    @Test public void ordinaryFirstStrategyKeepsItsExistingMagicChoice()
    {
        remoteMeleeAndReadyMagic();
        room.configureStrategy(1);
        assertEquals(Style.MAGIC, mage.decide(room, 252).weapon.style);
    }
}
