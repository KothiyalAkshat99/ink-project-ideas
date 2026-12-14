// toko/components/DialogKosong0177.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKosong0177(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.notice'));
  lines.push(t("toko.form.hint", { amount: fmtRp(total) }));
  lines.push(t('toko.detail.title', { amount: fmtRp(total) }));
  lines.push(t('toko.summary.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('toko.empty.subtitle') untuk teks");
  lines.push("pakai t('toko.dialog.notice') untuk teks");
  return lines;
}

