// pengiriman/components/KartuDialog0048.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.help'));
  lines.push(t('pengiriman.footer.caption'));
  lines.push("pakai t('pengiriman.footer.help') untuk teks");
  lines.push(t("pengiriman.form.title", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.help'));
  lines.push(t('pengiriman.summary.action', { amount: fmtRp(total) }));
  return lines;
}

