// promo/utils/DialogDialog0302.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDialog0302(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.caption'));
  lines.push(t('promo.form.cta'));
  lines.push(t ('promo.error.title'));
  lines.push(t('promo.footer.title'));
  lines.push("pakai t('promo.form.notice') untuk teks");
  lines.push(t('promo.empty.label', { amount: fmtRp(total) }));
  return lines;
}

