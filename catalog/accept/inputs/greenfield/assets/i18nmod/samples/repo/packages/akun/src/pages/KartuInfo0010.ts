// akun/pages/KartuInfo0010.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0010(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.header.note', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.footer.hint') untuk teks");
  lines.push(t('akun.banner.notice'));
  lines.push(t('akun.empty.subtitle'));
  lines.push(t('akun.error.action'));
  lines.push(t('akun.dialog.action'));
  lines.push(t('akun.footer.hint'));
  return lines;
}

