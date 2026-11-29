package org.localscape.nylocas.ranger;

import org.junit.Test;
import org.localscape.nylocas.ranger.RangerStrategy.*;
import static org.junit.Assert.*;

public class RangerStrategyTwoCleanupRolesTest
{
	private final RangerStrategy ranger = new RangerStrategy();
	private int key;

	private Room room()
	{
		Room room = new Room();
		room.configureStrategy(2);
		room.wave = 31;
		room.spawns[29] = 80;
		room.spawns[30] = 96;
		room.spawns[31] = 100;
		room.player = RangerStrategy.tile(3295, 4248);
		return room;
	}

	private Crab crab(Room room, Style style, int x, int y)
	{
		Crab crab = new Crab(++key, key, 110, room.wave, Lane.SPLIT, (char) 0, false,
			style, RangerStrategy.tile(x, y));
		crab.pendingDamage = 0;
		room.crabs.add(crab);
		return crab;
	}

	private static Crab selected(Decision decision)
	{
		return decision.target != null ? decision.target : decision.approach;
	}

	@Test
	public void rangersComeBeforePartnerNullMagicAndLocalMelee()
	{
		Room room = room();
		Crab green = crab(room, Style.RANGE, 3300, 4248);
		crab(room, Style.MAGIC, 3295, 4251).partnerNulled = true;
		crab(room, Style.MELEE, 3294, 4248);
		assertSame(green, ranger.decide(room, 125).target);
	}

	@Test
	public void aRangeApproachKeepsItsDutyBeforeAnImmediateMagicShot()
	{
		Room room = room();
		Crab green = crab(room, Style.RANGE, 3304, 4251);
		crab(room, Style.MAGIC, 3295, 4251);
		assertSame(green, selected(ranger.decide(room, 125)));
	}

	@Test
	public void northMagicIsPreferredWithoutPartnerTelemetry()
	{
		Room room = room();
		crab(room, Style.MAGIC, 3295, 4245);
		Crab north = crab(room, Style.MAGIC, 3295, 4251);
		assertSame(north, ranger.decide(room, 125).target);
	}

	@Test
	public void northMagicStillWinsWithAHumanPartnersObservedWeapon()
	{
		Room room = room();
		room.observePartner(RangerStrategy.tile(3295, 4245), 125);
		room.observePartnerWeapon(34725);
		crab(room, Style.MAGIC, 3295, 4245);
		Crab north = crab(room, Style.MAGIC, 3295, 4251);
		crab(room, Style.MELEE, 3294, 4248);
		assertSame(north, ranger.decide(room, 125).target);
	}

	@Test
	public void everySouthMagicIsStillEligibleWhenNoNorthMagicExists()
	{
		Room room = room();
		Crab south = crab(room, Style.MAGIC, 3295, 4245);
		assertSame(south, ranger.decide(room, 125).target);
	}

	@Test
	public void anUnavailableNorthDoesNotBlockSouth()
	{
		for (int guard = 0; guard < 5; guard++)
		{
			ranger.reset();
			Room room = room();
			Crab north = crab(room, Style.MAGIC, 3295, 4251);
			Crab south = crab(room, Style.MAGIC, 3295, 4245);
			if (guard == 0) north.nulled = true;
			if (guard == 1) north.pendingDamage = north.hp;
			if (guard == 2) { north.claimedUntil = 130; north.pendingDamage = -1; }
			if (guard == 3) { north.ownHitUntil = 130; north.ownHitHp = north.hp; north.pendingDamage = -1; }
			if (guard == 4) room.obstructed.add(north.key);
			assertSame("guard " + guard, south, ranger.decide(room, 125).target);
		}
	}

	@Test
	public void aNorthApproachDoesNotDelayAnImmediateSouthShot()
	{
		Room room = room();
		room.player = RangerStrategy.tile(3295, 4243);
		crab(room, Style.MAGIC, 3295, 4254);
		Crab south = crab(room, Style.MAGIC, 3295, 4245);
		assertSame(south, ranger.decide(room, 125).target);
	}

	@Test
	public void cooldownCanMakeBothSidesEquallyReadyAndRestoreNorthPreference()
	{
		Room room = room();
		room.player = RangerStrategy.tile(3295, 4243);
		room.ready = 128;
		Crab north = crab(room, Style.MAGIC, 3295, 4254);
		crab(room, Style.MAGIC, 3295, 4245);
		assertSame(north, selected(ranger.decide(room, 125)));
	}

	@Test
	public void nonlethalQueuedDamageDoesNotRemoveTheRangersDuty()
	{
		Room room = room();
		Crab green = crab(room, Style.RANGE, 3300, 4248);
		green.pendingDamage = 2;
		green.claimedUntil = 130;
		crab(room, Style.MAGIC, 3295, 4251);
		assertSame(green, ranger.decide(room, 125).target);
	}

	@Test
	public void lethalQueuedRangeDamageReleasesTheRangerForMagic()
	{
		Room room = room();
		Crab green = crab(room, Style.RANGE, 3300, 4248);
		green.pendingDamage = green.hp;
		Crab blue = crab(room, Style.MAGIC, 3295, 4251);
		assertSame(blue, ranger.decide(room, 125).target);
	}

	@Test
	public void aFreshMagicParentRemainsSharedCleanupWork()
	{
		Room room = room();
		Crab parent = new Crab(++key, key, 110, 30, Lane.EAST, (char) 0, true,
			Style.MAGIC, RangerStrategy.tile(3295, 4251));
		parent.pendingDamage = 0;
		room.crabs.add(parent);
		assertSame(parent, ranger.decide(room, 125).target);
	}

	@Test
	public void completedWaveThirtyPacketsAllowTheSameOrdinaryRoleOrder()
	{
		Room room = room();
		room.wave = 30;
		room.spawns[31] = -1;
		crab(room, Style.MAGIC, 3295, 4251);
		Crab green = crab(room, Style.RANGE, 3300, 4248);
		assertSame(green, ranger.decide(room, 125).target);
		assertTrue(room.cleanup);
	}

	@Test
	public void newWaveThirtyOnePacketsRevokeTheEarlierCleanupGap()
	{
		Room room = room();
		room.cleanup = true;
		room.spawns[31] = 124;
		Crab west = new Crab(++key, key, 124, 31, Lane.WEST, 'S', false,
			Style.MELEE, RangerStrategy.tile(3291, 4248));
		room.crabs.add(west);
		crab(room, Style.MAGIC, 3295, 4251);
		ranger.decide(room, 125);
		assertFalse(room.cleanup);
	}

	@Test
	public void ordinaryMagicStillPrecedesIdleMeleeHelp()
	{
		Room room = room();
		Crab blue = crab(room, Style.MAGIC, 3295, 4251);
		crab(room, Style.MELEE, 3294, 4248);
		assertSame(blue, ranger.decide(room, 125).target);
	}

	@Test
	public void theFirstGreenSouthChinRemainsProtectedAcrossWaveThirtyOne()
	{
		Room room = room();
		room.spawns[30] = 120;
		room.spawns[31] = 124;
		Crab south = new Crab(++key, key, 120, 30, Lane.SOUTH, 'E', false,
			Style.RANGE, RangerStrategy.tile(3295, 4245));
		south.pendingDamage = 0;
		room.crabs.add(south);
		Crab blue = crab(room, Style.MAGIC, 3295, 4251);
		blue.partnerNulled = true;
		Decision decision = ranger.decide(room, 125);
		assertSame(south, decision.target);
		assertEquals("South chin flicker 30", decision.rule);
		assertFalse(room.cleanup);
	}

	@Test
	public void theOriginalWestThirtyRecoveryKeepsItsMandatoryPriority()
	{
		Room room = room();
		Crab parent = new Crab(++key, key, 100, 30, Lane.WEST, (char) 0, true,
			Style.MELEE, RangerStrategy.tile(3294, 4248));
		parent.pendingDamage = 0;
		room.crabs.add(parent);
		crab(room, Style.RANGE, 3300, 4248);
		Decision decision = ranger.decide(room, 126);
		assertSame(parent, decision.target);
		assertEquals(Weapon.SULPHUR, decision.weapon);
	}

	@Test
	public void dimmedNorthMagicCannotDisplaceFreshSouthMagic()
	{
		Room room = room();
		Crab north = new Crab(++key, key, 80, 29, Lane.SPLIT, (char) 0, false,
			Style.MAGIC, RangerStrategy.tile(3295, 4251));
		north.pendingDamage = 0;
		room.crabs.add(north);
		Crab south = crab(room, Style.MAGIC, 3295, 4245);
		assertSame(south, ranger.decide(room, 125).target);
	}
}
