package net.runelite.client.plugins.localdev;

/** Versioned by its prefix; all coordinates refer to the player's live instance. */
final class NylocasGuideSnapshot
{
	static final String PREFIX = "localscape:nyloguide:";
	final int role, strategy, index, npcId, x, y, tileX, tileY, plane, weapon;
	final boolean special, barrage, ready;
	final String reason;

	private NylocasGuideSnapshot(int[] values, String reason)
	{
		role = values[0]; strategy = values[1]; index = values[2]; npcId = values[3];
		x = values[4]; y = values[5]; tileX = values[6]; tileY = values[7]; plane = values[8];
		weapon = values[9]; special = values[10] == 1; barrage = values[11] == 1; ready = values[12] == 1;
		this.reason = reason;
	}

	static NylocasGuideSnapshot parse(String message)
	{
		if (message == null || !message.startsWith(PREFIX)) return null;
		String[] parts = message.substring(PREFIX.length()).split(":", 14);
		if (parts.length != 14) return null;
		try
		{
			int[] v = new int[13];
			for (int i = 0; i < v.length; i++) v[i] = Integer.parseInt(parts[i]);
			if (v[0] < 0 || v[0] > 1 || v[1] < 1 || v[1] > 2 || v[2] < -1 || v[2] >= 65535
				|| (v[2] >= 0 && (v[3] < 8342 || v[3] > 8353)) || (v[2] == -1 && v[3] != -1)
				|| v[8] < 0 || v[8] > 3 || v[9] <= 0) return null;
			for (int i = 4; i <= 7; i++) if (v[i] < 0 || v[i] > 16383) return null;
			for (int i = 10; i <= 12; i++) if (v[i] < 0 || v[i] > 1) return null;
			return new NylocasGuideSnapshot(v, parts[13]);
		}
		catch (NumberFormatException ignored) { return null; }
	}
}
