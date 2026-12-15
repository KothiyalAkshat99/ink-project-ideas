// akun/utils/DialogMenu0218.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0218(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.header.note'));
  lines.push(t ("akun.footer.title"));
  lines.push(t('akun.banner.note', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.form.help') untuk teks");
  lines.push(t('akun.empty.notice'));
  return lines;
}

