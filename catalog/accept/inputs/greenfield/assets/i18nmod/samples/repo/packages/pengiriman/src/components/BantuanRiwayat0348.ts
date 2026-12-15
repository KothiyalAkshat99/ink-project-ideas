// pengiriman/components/BantuanRiwayat0348.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.subtitle'));
  lines.push(t('pengiriman.summary.note', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.dialog.cta') untuk teks");
  lines.push(t ('pengiriman.list.help'));
  lines.push(t('pengiriman.header.cta'));
  return lines;
}

