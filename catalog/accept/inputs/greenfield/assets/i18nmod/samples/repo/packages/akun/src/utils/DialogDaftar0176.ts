// akun/utils/DialogDaftar0176.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0176(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.dialog.cta') untuk teks");
  lines.push(t("akun.summary.cta", { amount: fmtRp(total) }));
  // TODO: t('akun.form.notice') belum ada terjemahan untuk mitra
  lines.push(t('akun.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('akun.form.help'));
  lines.push(t('akun.summary.action', { amount: fmtRp(total) }));
  return lines;
}

