package net.runelite.client.plugins.localdev;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics2D;
import java.awt.Polygon;
import java.awt.Rectangle;
import java.util.Arrays;
import net.runelite.api.Client;
import net.runelite.api.GameState;
import net.runelite.api.NPC;
import net.runelite.api.Perspective;
import net.runelite.api.Point;
import net.runelite.api.WorldView;
import net.runelite.api.coords.LocalPoint;
import net.runelite.api.coords.WorldPoint;
import net.runelite.api.widgets.WidgetItem;
import net.runelite.client.ui.overlay.Overlay;
import net.runelite.client.ui.overlay.OverlayLayer;
import net.runelite.client.ui.overlay.OverlayPosition;
import net.runelite.client.ui.overlay.OverlayUtil;
import net.runelite.client.ui.overlay.WidgetItemOverlay;

final class NylocasGuideOverlay extends Overlay
{
	private static final Color TARGET = new Color(80, 255, 180);
	private static final Color SETUP = new Color(255, 210, 80);
	private final Client client;
	private int role = -1, strategy = 1, updated;
	private NylocasGuideSnapshot pending, current;
	private NPC target;

	final WidgetItemOverlay weapons = new WidgetItemOverlay()
	{
		{ showOnInventory(); showOnEquipment(); }

		@Override
		public void renderItemOverlay(Graphics2D graphics, int itemId, WidgetItem item)
		{
			if (active() && itemId == current.weapon)
			{
				Rectangle bounds = item.getCanvasBounds();
				graphics.setColor(SETUP);
				graphics.drawRect(bounds.x, bounds.y, bounds.width, bounds.height);
			}
		}
	};

	NylocasGuideOverlay(Client client)
	{
		this.client = client;
		setPosition(OverlayPosition.DYNAMIC);
		setLayer(OverlayLayer.ABOVE_SCENE);
	}

	void select(int role, int strategy)
	{
		this.role = role;
		this.strategy = strategy;
		reset();
	}

	String command()
	{
		return "nyloguide " + (role < 0 ? "off" : role == 0 ? "range" : "mage") + " " + strategy;
	}

	void receive(String message)
	{
		if ((NylocasGuideSnapshot.PREFIX + "clear").equals(message))
		{
			reset();
			return;
		}
		NylocasGuideSnapshot snapshot = NylocasGuideSnapshot.parse(message);
		if (snapshot != null && snapshot.role == role && snapshot.strategy == strategy) pending = snapshot;
	}

	void tick()
	{
		if (pending == null) return;
		current = pending;
		pending = null;
		updated = client.getTickCount();
		target = null;
		WorldView world = client.getTopLevelWorldView();
		if (world != null && current.index >= 0)
		{
			NPC npc = world.npcs().byIndex(current.index);
			// NPC movement and passive/combat transformations can precede this callback.
			// Bind a nearby nylo of the same size, then follow that actual NPC object.
			if (npc != null && sameSize(npc.getId(), current.npcId)
				&& npc.getWorldLocation().distanceTo(new WorldPoint(current.x, current.y, current.plane)) <= 2)
			{
				target = npc;
			}
		}
	}

	void despawn(NPC npc)
	{
		if (target == npc)
		{
			current = null;
			target = null;
		}
		// A newer suggestion may have arrived before the old NPC's despawn event.
		if (pending != null && pending.index == npc.getIndex()) pending = null;
	}

	void reset()
	{
		pending = null;
		current = null;
		target = null;
	}

	private boolean active()
	{
		WorldView world = client.getTopLevelWorldView();
		return role >= 0 && current != null && client.getGameState() == GameState.LOGGED_IN
			&& client.getTickCount() - updated <= 2 && world != null && world.getPlane() == current.plane
			&& world.getMapRegions() != null && Arrays.stream(world.getMapRegions()).anyMatch(id -> id == 13122);
	}

	private static boolean sameSize(int id, int observed)
	{
		return id >= 8342 && id <= 8353 && (id - 8342) % 6 / 3 == (observed - 8342) % 6 / 3;
	}

	@Override
	public Dimension render(Graphics2D graphics)
	{
		if (!active()) return null;
		String weapon = client.getItemDefinition(current.weapon).getName()
			+ (current.barrage ? " · Ice barrage" : "") + (current.special ? " · SPECIAL" : "");
		if (target != null && sameSize(target.getId(), current.npcId) && !target.isDead())
		{
			Polygon body = target.getCanvasTilePoly();
			if (body != null) OverlayUtil.renderPolygon(graphics, body, TARGET);
			Point label = target.getCanvasTextLocation(graphics, weapon, target.getLogicalHeight() + 35);
			if (label != null) OverlayUtil.renderTextLocation(graphics, label, weapon, TARGET);
		}
		LocalPoint local = LocalPoint.fromWorld(client, new WorldPoint(current.tileX, current.tileY, current.plane));
		if (local != null)
		{
			Polygon tile = Perspective.getCanvasTilePoly(client, local);
			if (tile != null) OverlayUtil.renderPolygon(graphics, tile, SETUP);
		}
		return null;
	}
}
