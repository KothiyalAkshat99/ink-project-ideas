// pengiriman/utils/BantuanPilihan0155.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPilihan0155(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.label'));
  lines.push(t('pengiriman.banner.action'));
  lines.push(t('pengiriman.list.cta'));
  lines.push(t('pengiriman.dialog.help'));
  lines.push(t('pengiriman.list.action', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.footer.action') untuk teks");
  return lines;
}

