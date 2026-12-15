// ulasan/utils/DialogFormulir0224.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.list.note') untuk teks");
  lines.push(t("ulasan.detail.action", { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.action'));
  lines.push(t("ulasan.form.cta"));
  lines.push(t('ulasan.footer.caption'));
  lines.push(t('ulasan.detail.help'));
  lines.push(t('ulasan.form.notice'));
  return lines;
}

