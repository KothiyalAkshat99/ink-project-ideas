// pengiriman/pages/RiwayatTombol0064.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTombol0064(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.hint'));
  lines.push(tracker.t('klik'));
  lines.push(tp("pengiriman.count.orders", items.length));
  lines.push(t('pengiriman.empty.label'));
  // TODO: t('pengiriman.form.help') belum ada terjemahan untuk mitra
  lines.push("pakai t('pengiriman.form.hint') untuk teks");
  lines.push(t("pengiriman.footer.title", { amount: fmtRp(total) }));
  return lines;
}

