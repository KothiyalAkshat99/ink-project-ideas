// promo/components/KosongFormulir0453.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFormulir0453(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('promo.header.note', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.footer.label') untuk teks");
  lines.push(t('promo.header.subtitle'));
  lines.push("pakai t('promo.error.action') untuk teks");
  lines.push(t("promo.header.hint"));
  return lines;
}

