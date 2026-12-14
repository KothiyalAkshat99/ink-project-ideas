// akun/utils/MenuFilter0188.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0188(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.error.title"));
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  lines.push("pakai t('akun.error.cta') untuk teks");
  lines.push(t('akun.header.notice'));
  lines.push(t('akun.form.cta'));
  lines.push(t('akun.banner.title', { amount: fmtRp(total) }));
  return lines;
}

