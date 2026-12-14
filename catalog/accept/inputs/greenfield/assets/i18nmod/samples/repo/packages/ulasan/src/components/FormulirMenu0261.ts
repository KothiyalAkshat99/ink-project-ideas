// ulasan/components/FormulirMenu0261.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.header.action') untuk teks");
  lines.push(t('ulasan.footer.notice'));
  lines.push(t('ulasan.banner.caption'));
  lines.push(t("ulasan.empty.action"));
  lines.push(t('ulasan.list.caption'));
  lines.push(t('ulasan.form.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.notice'));
  return lines;
}

