package net.runelite.client.plugins.localdev;

import java.awt.Graphics2D;
import java.awt.Rectangle;
import java.awt.image.BufferedImage;
import net.runelite.api.Client;
import net.runelite.api.GameState;
import net.runelite.api.IndexedObjectSet;
import net.runelite.api.ItemComposition;
import net.runelite.api.NPC;
import net.runelite.api.Point;
import net.runelite.api.WorldView;
import net.runelite.api.coords.WorldPoint;
import net.runelite.api.widgets.WidgetItem;
import org.junit.Test;

import static org.junit.Assert.*;
import static org.mockito.Mockito.*;

public class NylocasGuideOverlayTest
{
	@Test
	public void overheadSurvivesMovementBetweenTheSuggestionAndTheClientTick()
	{
		Scene scene = new Scene();
		when(scene.npc.getWorldLocation()).thenReturn(new WorldPoint(3295, 4248, 0));
		scene.overlay.receive(scene.message);
		scene.overlay.tick();
		scene.overlay.render(scene.graphics);
		verify(scene.graphics).drawString("Toxic blowpipe", 100, 100);
	}

	@Test
	public void overheadSurvivesTheSameNylosCombatTransformation()
	{
		Scene scene = new Scene();
		scene.overlay.receive(scene.message);
		scene.overlay.tick();
		when(scene.npc.getId()).thenReturn(8349);
		scene.overlay.render(scene.graphics);
		verify(scene.graphics).drawString("Toxic blowpipe", 100, 100);
	}

	@Test
	public void doesNotDrawAnInfoBox()
	{
		Scene scene = new Scene();
		scene.overlay.receive(scene.message);
		scene.overlay.tick();
		scene.overlay.render(scene.graphics);
		verify(scene.graphics, never()).fillRoundRect(anyInt(), anyInt(), anyInt(), anyInt(), anyInt(), anyInt());
	}

	@Test
	public void doesNotBindAnUnrelatedDistantNpcInTheSameSlot()
	{
		Scene scene = new Scene();
		when(scene.npc.getWorldLocation()).thenReturn(new WorldPoint(3301, 4249, 0));
		scene.overlay.receive(scene.message);
		scene.overlay.tick();
		scene.overlay.render(scene.graphics);
		verify(scene.npc, never()).getCanvasTextLocation(any(), anyString(), anyInt());
	}

	@Test
	public void despawningThePreviousTargetKeepsTheAlreadyReceivedNextSuggestion()
	{
		Scene scene = new Scene();
		scene.overlay.receive(scene.message);
		scene.overlay.tick();
		NPC next = mock(NPC.class);
		when(next.getId()).thenReturn(8343);
		when(next.getWorldLocation()).thenReturn(new WorldPoint(3295, 4249, 0));
		when(scene.client.getTopLevelWorldView().npcs().byIndex(13)).thenReturn(next);
		scene.overlay.receive(scene.message.replace(":12:8343:", ":13:8343:"));
		scene.overlay.despawn(scene.npc);
		scene.overlay.tick();
		scene.overlay.render(scene.graphics);
		verify(next).getCanvasTextLocation(eq(scene.graphics), eq("Toxic blowpipe"), anyInt());
	}

	private static final class Scene
	{
		final Client client = mock(Client.class);
		final NPC npc = mock(NPC.class);
		final Graphics2D graphics = mock(Graphics2D.class);
		final NylocasGuideOverlay overlay = new NylocasGuideOverlay(client);
		final String message = "localscape:nyloguide:0:1:12:8343:3295:4249:3295:4248:0:12926:0:0:0:Prepare next attack";

		Scene()
		{
			WorldView world = mock(WorldView.class);
			IndexedObjectSet<NPC> npcs = mock(IndexedObjectSet.class);
			when(client.getTopLevelWorldView()).thenReturn(world);
			when(world.npcs()).thenAnswer(call -> npcs);
			when(npcs.byIndex(12)).thenReturn(npc);
			when(world.getMapRegions()).thenReturn(new int[]{13122});
			when(client.getGameState()).thenReturn(GameState.LOGGED_IN);
			when(npc.getId()).thenReturn(8343);
			when(npc.getIndex()).thenReturn(12);
			when(npc.getWorldLocation()).thenReturn(new WorldPoint(3295, 4249, 0));
			when(npc.getCanvasTextLocation(eq(graphics), anyString(), anyInt())).thenReturn(new Point(100, 100));
			ItemComposition weapon = mock(ItemComposition.class);
			when(client.getItemDefinition(12926)).thenReturn(weapon);
			when(weapon.getName()).thenReturn("Toxic blowpipe");
			when(graphics.getFontMetrics()).thenReturn(new BufferedImage(1, 1, BufferedImage.TYPE_INT_ARGB).createGraphics().getFontMetrics());
			overlay.select(0, 1);
		}
	}

	private static final String MESSAGE = "localscape:nyloguide:0:2:-1:-1:0:0:3295:4248:0:34725:1:0:0:Prepare west magic";

	@Test
	public void parsesWeaponSpecialAndMovementAndRejectsInvalidTransport()
	{
		NylocasGuideSnapshot snapshot = NylocasGuideSnapshot.parse(MESSAGE);
		assertNotNull(snapshot);
		assertEquals(34725, snapshot.weapon);
		assertTrue(snapshot.special);
		assertFalse(snapshot.ready);
		assertEquals(-1, snapshot.index);
		for (String message : new String[]{null, "", "localscape:nyloguide:clear", MESSAGE.replace(":34725:", ":oops:"),
			MESSAGE.replace(":3295:", ":-1:"), MESSAGE.replace(":0:2:", ":2:2:")})
			assertNull(NylocasGuideSnapshot.parse(message));
	}

	@Test
	public void highlightsOnlyTheSelectedWeaponAndExpiresOrClearsSuggestions()
	{
		Client client = mock(Client.class);
		WorldView world = mock(WorldView.class);
		when(client.getTopLevelWorldView()).thenReturn(world);
		when(world.getMapRegions()).thenReturn(new int[]{13122});
		when(client.getGameState()).thenReturn(GameState.LOGGED_IN);
		when(client.getTickCount()).thenReturn(10);
		NylocasGuideOverlay overlay = new NylocasGuideOverlay(client);
		overlay.select(0, 2);
		WidgetItem item = mock(WidgetItem.class);
		when(item.getCanvasBounds()).thenReturn(new Rectangle(10, 20, 30, 40));
		Graphics2D graphics = mock(Graphics2D.class);
		overlay.receive(MESSAGE);
		overlay.tick();
		overlay.weapons.renderItemOverlay(graphics, 34725, item);
		verify(graphics).drawRect(10, 20, 30, 40);
		clearInvocations(graphics);
		overlay.weapons.renderItemOverlay(graphics, 12926, item);
		verifyNoInteractions(graphics);
		when(client.getTickCount()).thenReturn(13);
		overlay.weapons.renderItemOverlay(graphics, 34725, item);
		verifyNoInteractions(graphics);
		overlay.receive(MESSAGE);
		overlay.tick();
		overlay.receive("localscape:nyloguide:clear");
		overlay.weapons.renderItemOverlay(graphics, 34725, item);
		verifyNoInteractions(graphics);
		overlay.select(1, 2);
		overlay.receive(MESSAGE);
		overlay.tick();
		overlay.weapons.renderItemOverlay(graphics, 34725, item);
		verifyNoInteractions(graphics);
	}
}
