package net.runelite.client.plugins.localdev;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.util.ArrayList;
import java.util.List;
import javax.inject.Inject;
import javax.swing.SwingUtilities;
import net.runelite.api.ChatMessageType;
import net.runelite.api.Client;
import net.runelite.api.GameState;
import net.runelite.api.ItemComposition;
import net.runelite.api.events.ChatMessage;
import net.runelite.api.events.ClientTick;
import net.runelite.api.events.GameStateChanged;
import net.runelite.api.events.GameTick;
import net.runelite.api.events.NpcDespawned;
import net.runelite.api.events.ScriptCallbackEvent;
import net.runelite.api.gameval.VarbitID;
import net.runelite.client.callback.ClientThread;
import net.runelite.client.eventbus.Subscribe;
import net.runelite.client.plugins.Plugin;
import net.runelite.client.plugins.PluginDescriptor;
import net.runelite.client.plugins.localgear.GearPresetsPlugin;
import net.runelite.client.ui.ClientToolbar;
import net.runelite.client.ui.NavigationButton;
import net.runelite.client.ui.PluginPanel;
import net.runelite.client.ui.overlay.OverlayManager;

@PluginDescriptor(
	name = "Local Development",
	description = "Theatre controls, Nylocas bots, shared gear setups, and debug tools for the local server",
	tags = {"local", "development", "theatre", "bots", "gear", "debug"},
	enabledByDefault = true
)
public class LocalDevPlugin extends Plugin
{
	@Inject
	private Client client;

	@Inject
	private ClientThread clientThread;

	@Inject
	private ClientToolbar clientToolbar;

	@Inject
	private GearPresetsPlugin gearPresets;

	@Inject
	private OverlayManager overlayManager;
	private NylocasGuideOverlay nyloGuide;

	private final ZealPrayer zealPrayer = new ZealPrayer();
	private final List<LocalItem> items = new ArrayList<>();
	private volatile LocalDevPanel panel;
	private NavigationButton navigation;
	private volatile TheatreControlsPanel theatrePanel;
	private volatile LocalToolsPanel toolsPanel;
	private volatile int session;
	private int nextItemId;
	private boolean itemsLoaded;

	@Override
	protected void startUp()
	{
		nyloGuide = new NylocasGuideOverlay(client);
		overlayManager.add(nyloGuide);
		overlayManager.add(nyloGuide.weapons);
		panel = new LocalDevPanel(this::submit);
		theatrePanel = new TheatreControlsPanel(this::submit);
		PluginPanel gearPanel = gearPresets.startUp();
		toolsPanel = new LocalToolsPanel(this::submit, theatrePanel, gearPanel, panel);
		navigation = NavigationButton.builder()
			.tooltip("Local Development")
			.icon(createIcon())
			.priority(1)
			.panel(toolsPanel)
			.build();
		clientToolbar.addNavigation(navigation);
		clientThread.invokeLater(() -> updateLoginState(client.getGameState()));
	}

	@Override
	protected void shutDown()
	{
		NylocasGuideOverlay oldGuide = nyloGuide;
		nyloGuide = null;
		overlayManager.remove(oldGuide);
		overlayManager.remove(oldGuide.weapons);
		clientThread.invokeLater(() ->
		{
			if (client.getGameState() == GameState.LOGGED_IN) client.runScript(49, "nyloguide off");
		});
		session++;
		clientToolbar.removeNavigation(navigation);
		gearPresets.shutDown();
		toolsPanel = null;
		theatrePanel = null;
		LocalDevPanel oldPanel = panel;
		panel = null;
		SwingUtilities.invokeLater(oldPanel::close);
		clientThread.invokeLater(() ->
		{
			resetItems();
			zealPrayer.setEnabled(false);
			zealPrayer.update(client);
		});
	}

	@Subscribe
	public void onGameStateChanged(GameStateChanged event)
	{
		if (nyloGuide != null)
		{
			nyloGuide.reset();
			if (event.getGameState() == GameState.LOGGED_IN) client.runScript(49, nyloGuide.command());
		}
		gearPresets.onGameStateChanged(event);
		updateLoginState(event.getGameState());
		if (event.getGameState() == GameState.LOGGED_IN)
		{
			client.addChatMessage(ChatMessageType.GAMEMESSAGE, "", "Custom RuneLite build active.", "");
		}
	}

	@Subscribe
	public void onGameTick(GameTick event)
	{
		if (nyloGuide != null) nyloGuide.tick();
		gearPresets.onGameTick(event);
		updateTheatreRaidState();
		updateSpellbook();
	}

	@Subscribe
	public void onChatMessage(ChatMessage event)
	{
		gearPresets.onChatMessage(event);
		if (event.getType() == ChatMessageType.CONSOLE)
		{
			if (nyloGuide != null) nyloGuide.receive(event.getMessage());
			if ("localscape:zeal:1".equals(event.getMessage()) || "localscape:zeal:0".equals(event.getMessage()))
			{
				zealPrayer.setEnabled("localscape:zeal:1".equals(event.getMessage()));
				zealPrayer.update(client);
				return;
			}

		}
	}

	@Subscribe
	public void onNpcDespawned(NpcDespawned event)
	{
		if (nyloGuide != null) nyloGuide.despawn(event.getNpc());
	}

	@Subscribe
	public void onScriptCallbackEvent(ScriptCallbackEvent event)
	{
		if (!"chatFilterCheck".equals(event.getEventName())) return;
		int size = client.getIntStackSize();
		if (size < 3 || client.getIntStack()[size - 2] != ChatMessageType.CONSOLE.getType()) return;
		String message = (String) client.getObjectStack()[client.getObjectStackSize() - 1];
		if (message.startsWith(NylocasGuideSnapshot.PREFIX)) client.getIntStack()[size - 3] = 0;
	}

	@Subscribe
	public void onClientTick(ClientTick event)
	{
		if (client.getGameState() == GameState.LOGGED_IN)
		{
			zealPrayer.update(client);
		}
		if (panel == null || itemsLoaded || client.getGameState() != GameState.LOGGED_IN)
		{
			return;
		}

		// Read definitions on the client thread in small batches to keep the game responsive.
		int end = Math.min(nextItemId + 250, client.getItemCount());
		for (; nextItemId < end; nextItemId++)
		{
			ItemComposition item = client.getItemDefinition(nextItemId);
			String name = item.getMembersName();
			if (name != null && !name.trim().isEmpty() && !"null".equalsIgnoreCase(name)
				&& item.getPlaceholderTemplateId() == -1)
			{
				items.add(new LocalItem(nextItemId, name, item.getNote() != -1));
			}
		}
		if (nextItemId >= client.getItemCount())
		{
			itemsLoaded = true;
			List<LocalItem> snapshot = new ArrayList<>(items);
			updatePanel(current -> current.setItems(snapshot));
		}
	}

	private void updateLoginState(GameState state)
	{
		if (state == GameState.LOGIN_SCREEN || state == GameState.HOPPING)
		{
			session++;
			resetItems();
			zealPrayer.setEnabled(false);
			zealPrayer.update(client);
			updatePanel(current -> current.setItems(null));
		}
		updatePanel(current -> current.setLoggedIn(state == GameState.LOGGED_IN));
		updateTheatrePanel(current -> current.setLoggedIn(state == GameState.LOGGED_IN));
		LocalToolsPanel currentTools = toolsPanel;
		SwingUtilities.invokeLater(() ->
		{
			if (currentTools != null && toolsPanel == currentTools)
			{
				currentTools.setLoggedIn(state == GameState.LOGGED_IN);
			}
		});
		if (state == GameState.LOGGED_IN)
		{
			updateTheatreRaidState();
			updateSpellbook();
		}
	}

	private void updateSpellbook()
	{
		int book = client.getVarbitValue(VarbitID.SPELLBOOK);
		updatePanel(current -> current.setSpellbook(book));
	}

	private void updateTheatreRaidState()
	{
		boolean started = client.getVarbitValue(VarbitID.TOB_CLIENT_PARTYSTATUS) == 2;
		updateTheatrePanel(current -> current.setRaidStarted(started));
		LocalToolsPanel currentTools = toolsPanel;
		SwingUtilities.invokeLater(() ->
		{
			if (currentTools != null && toolsPanel == currentTools)
			{
				currentTools.setRaidStarted(started);
			}
		});
	}

	private void resetItems()
	{
		items.clear();
		nextItemId = 0;
		itemsLoaded = false;
	}

	void submit(String command)
	{
		int requestedSession = session;
		clientThread.invokeLater(() ->
		{
			if (panel != null && requestedSession == session && client.getGameState() == GameState.LOGGED_IN)
			{
				if (command.startsWith("nyloguide ") && nyloGuide != null)
				{
					String[] parts = command.split(" ");
					nyloGuide.select("range".equals(parts[1]) ? 0 : "mage".equals(parts[1]) ? 1 : -1,
						Integer.parseInt(parts[2]));
				}
				client.runScript(49, command);
				updatePanel(current -> current.setStatus("Requested. See game chat for the result."));
				updateTheatrePanel(current -> current.setStatus("Requested. See game chat for the result."));
			}
		});
	}

	private void updatePanel(java.util.function.Consumer<LocalDevPanel> update)
	{
		LocalDevPanel current = panel;
		SwingUtilities.invokeLater(() ->
		{
			if (current != null && panel == current)
			{
				update.accept(current);
			}
		});
	}

	private void updateTheatrePanel(java.util.function.Consumer<TheatreControlsPanel> update)
	{
		TheatreControlsPanel current = theatrePanel;
		SwingUtilities.invokeLater(() ->
		{
			if (current != null && theatrePanel == current)
			{
				update.accept(current);
			}
		});
	}

	private static BufferedImage createIcon()
	{
		BufferedImage icon = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
		Graphics2D graphics = icon.createGraphics();
		graphics.setColor(new Color(240, 190, 70));
		graphics.drawRoundRect(0, 1, 15, 13, 3, 3);
		graphics.drawLine(3, 5, 6, 8);
		graphics.drawLine(6, 8, 3, 11);
		graphics.drawLine(9, 11, 12, 11);
		graphics.dispose();
		return icon;
	}
}
