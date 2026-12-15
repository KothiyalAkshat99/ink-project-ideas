// pengiriman/pages/KosongBanner0361.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.title'));
  lines.push("pakai t('pengiriman.error.label') untuk teks");
  lines.push(t("pengiriman.footer.hint", { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.banner.help') untuk teks");
  lines.push(t('pengiriman.form.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.help'));
  lines.push(tp('pengiriman.count.stores', items.length));
  return lines;
}

