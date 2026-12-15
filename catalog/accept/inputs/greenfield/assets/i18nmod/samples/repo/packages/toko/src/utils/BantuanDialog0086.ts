// toko/utils/BantuanDialog0086.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0086(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "toko.count.reviews",
      items.length,
    ),
  );
  lines.push(t('toko.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.form.label', { amount: fmtRp(total) }));
  lines.push(t ('toko.footer.note'));
  return lines;
}

