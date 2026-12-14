// akun/pages/CatatanDetail0457.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDetail0457(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.subtitle'));
  lines.push(t('akun.detail.caption', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.vouchers', items.length));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('akun.form.note', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.footer.hint') untuk teks");
  return lines;
}

