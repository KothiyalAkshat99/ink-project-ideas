// pengiriman/utils/RingkasanKartu0281.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0281(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.note'));
  lines.push("pakai t('pengiriman.dialog.subtitle') untuk teks");
  lines.push(t('pengiriman.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.help'));
  lines.push(t("pengiriman.dialog.action"));
  lines.push(t('pengiriman.list.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.help'));
  return lines;
}

