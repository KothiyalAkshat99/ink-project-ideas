// pengiriman/utils/BantuanDialog0062.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.detail.note"));
  lines.push(t('pengiriman.footer.subtitle'));
  lines.push(
    tp(
      "pengiriman.count.stores",
      items.length,
    ),
  );
  lines.push(t("pengiriman.list.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.hint'));
  lines.push(t('pengiriman.list.help', { amount: fmtRp(total) }));
  return lines;
}

