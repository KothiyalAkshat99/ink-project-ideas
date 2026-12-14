// pengiriman/pages/KosongStatus0448.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0448(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.help'));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(t('pengiriman.banner.cta'));
  lines.push(t('pengiriman.error.hint'));
  lines.push(t('pengiriman.detail.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.footer.title') untuk teks");
  lines.push(t("pengiriman.detail.cta"));
  return lines;
}

